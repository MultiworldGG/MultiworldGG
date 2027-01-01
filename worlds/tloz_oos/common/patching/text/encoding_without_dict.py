import heapq
import json
from collections import Counter
from itertools import chain

from ..Util import simple_hex
from .decoding import decode_text_direct
from .encoding import EncodedTextBlob, build_compact_table, encode_text_data


class Encoder:
    _threshold_score: int = 5
    _threshold_appearances: int = 4
    _min_size: int = 3
    _max_size_excluded: int = 20

    def __init__(self, text_dict_1: dict, text_dict_2: dict) -> None:
        self._text_dict_1 = text_dict_1
        self._text_dict_2 = text_dict_2
        self._uncompressed_text_blob: bytes = b""
        self._all_texts_bytes: list[bytes] = []
        self._slice_appearances: Counter[bytes] = Counter()
        self._scores: list[tuple[int, bytes]] = []
        self._blob_byte_owner: list[int] = []
        self._blob_span: dict[int, tuple[int, int]] = {}
        self._blob_next_span_id: int = 1
        self._occurence_cache: dict[bytes, list[int]] = {}

    def _prepare_texts(self) -> None:
        all_texts: list[list[int]] = sorted(
            chain(encode_text_data(self._text_dict_1).values(), encode_text_data(self._text_dict_2).values()),
            key=list.__len__,
            reverse=True,
        )
        self._all_texts_bytes = [bytes(text) for text in all_texts]

    def _select_slices(self) -> None:
        needed_texts_invalid_cuts: dict[bytes, set[int]] = {}
        needed_texts_valid_starts: dict[bytes, list[int]] = {}
        for text_bytes in self._all_texts_bytes:
            text_length = len(text_bytes)
            invalid_cuts = set()
            i = 0
            while i < text_length:
                if 0x02 <= text_bytes[i] < 0x10:
                    invalid_cuts.add(i + 1)
                    i += 1
                i += 1
            needed_texts_invalid_cuts[text_bytes] = invalid_cuts
            needed_texts_valid_starts[text_bytes] = [
                i for i in range(text_length - self._min_size) if i not in invalid_cuts
            ]

        for slice_size in range(self._min_size, self._max_size_excluded):
            for needed_text, invalid_cuts in needed_texts_invalid_cuts.items():
                valid_starts = needed_texts_valid_starts[needed_text]
                if slice_size != self._min_size:
                    text_len = len(needed_text)
                    valid_starts = [
                        i
                        for i in valid_starts
                        if i < text_len - slice_size
                        and (
                            i + slice_size in invalid_cuts
                            or (
                                i + 1 not in invalid_cuts
                                and self._slice_appearances[needed_text[i + 1 : i + slice_size]]
                                > self._threshold_appearances
                            )
                            or (
                                i + 1 in invalid_cuts
                                and (
                                    slice_size == self._min_size + 1
                                    or self._slice_appearances[needed_text[i + 2 : i + slice_size]]
                                    > self._threshold_appearances
                                )
                            )
                        )
                    ]
                    needed_texts_valid_starts[needed_text] = valid_starts
                self._slice_appearances.update(
                    needed_text[i : i + slice_size] for i in valid_starts if i + slice_size not in invalid_cuts
                )

        self._uncompressed_text_blob = b"\xff" + b"\xff".join(needed_texts_invalid_cuts) + b"\xff"
        self._blob_byte_owner = [0] * len(self._uncompressed_text_blob)

    def _compute_scores(self) -> None:
        for text_bytes, appearances in self._slice_appearances.items():
            if appearances <= self._threshold_appearances:
                continue
            score = (appearances - 1) * (len(text_bytes) - 2) - 3
            if score < self._threshold_score:
                continue
            self._scores.append((-score, text_bytes))

        heapq.heapify(self._scores)

    def _find_occurences(self, slice_bytes: bytes) -> list[int]:
        if slice_bytes in self._occurence_cache:
            return self._occurence_cache[slice_bytes]

        slice_length = len(slice_bytes)
        if slice_length == 3:
            find_start = 0
            result = []
            while True:
                slice_start = self._uncompressed_text_blob.find(slice_bytes, find_start)
                if slice_start == -1:
                    self._occurence_cache[slice_bytes] = result
                    return result
                result.append(slice_start)
                find_start = slice_start + 1
        else:
            result = [
                index
                for index in self._find_occurences(slice_bytes[:3])
                if self._uncompressed_text_blob.startswith(slice_bytes, index)
            ]
            self._occurence_cache[slice_bytes] = result
            return result

    def _slice_score(self, slice_bytes: bytes) -> tuple[int, list[int]]:
        occurrences = list(self._find_occurences(slice_bytes))
        slice_size = len(slice_bytes)
        score = -slice_size - 1
        for i in range(len(occurrences) - 1, -1, -1):
            occurrence_start = occurrences[i]
            gain = slice_size - 2
            first_conflict = 0
            second_conflict = 0
            extra_conflicts: set[int] | None = None
            for j in range(occurrence_start, occurrence_start + slice_size):
                owner = self._blob_byte_owner[j]
                if (
                    not owner
                    or owner == first_conflict
                    or owner == second_conflict
                    or (extra_conflicts is not None and owner in extra_conflicts)
                ):
                    continue
                if not first_conflict:
                    first_conflict = owner
                elif not second_conflict:
                    second_conflict = owner
                elif extra_conflicts is None:
                    extra_conflicts = {owner}
                else:
                    extra_conflicts.add(owner)
                conflict_span = self._blob_span[owner]
                gain -= conflict_span[1] - conflict_span[0] - 2

            if gain > 0:
                score += gain
            else:
                del occurrences[i]
        return score, occurrences

    def _reserve_slices(self, occurrences: list[int], slice_length: int) -> None:
        for occurrence_start in occurrences:
            start_conflict = self._blob_byte_owner[occurrence_start]
            if start_conflict:
                # Unclaim the left part of left con
                conflict_start = self._blob_span[start_conflict][0]
                self._blob_byte_owner[conflict_start:occurrence_start] = [0] * (occurrence_start - conflict_start)
            occurrence_end = occurrence_start + slice_length
            end_conflict = self._blob_byte_owner[occurrence_end - 1]
            if end_conflict:
                conflict_end = self._blob_span[end_conflict][1]
                self._blob_byte_owner[occurrence_end:conflict_end] = [0] * (conflict_end - occurrence_end)

            span_id = self._blob_next_span_id
            self._blob_byte_owner[occurrence_start:occurrence_end] = [span_id] * slice_length
            self._blob_span[span_id] = (occurrence_start, occurrence_end)
            self._blob_next_span_id = span_id + 1

    def _create_dict(self) -> dict[str, str]:
        new_dict = {}
        dict_index = 0
        while dict_index < 0x400:
            old_score, slice_bytes = self._scores[0]
            old_score = -old_score
            score, occurrences = self._slice_score(slice_bytes)
            if score < self._threshold_score:
                heapq.heappop(self._scores)
                continue
            if old_score - score > self._threshold_score:
                heapq.heapreplace(self._scores, (-score, slice_bytes))
                continue
            heapq.heappop(self._scores)
            self._reserve_slices(occurrences, len(slice_bytes))
            parsed_text = decode_text_direct([*slice_bytes, 0])
            new_dict[f"DICT{dict_index // 0x100}_{simple_hex(dict_index % 0x100)}"] = parsed_text
            dict_index += 1
        return new_dict

    def encode_text(self) -> tuple[EncodedTextBlob, EncodedTextBlob]:
        self._prepare_texts()
        self._select_slices()
        self._compute_scores()
        new_dict = self._create_dict()

        encoded_dict1 = encode_text_data(self._text_dict_1, new_dict)
        encoded_dict1.update(encode_text_data(new_dict))
        encoded_dict2 = encode_text_data(self._text_dict_2, new_dict)
        return build_compact_table(encoded_dict1), build_compact_table(encoded_dict2)
