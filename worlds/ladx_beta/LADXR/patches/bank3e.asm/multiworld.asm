; Handle the multiworld link

MainLoop:
    ; check these early before checking for safe frame to minimize
    ; main loop in most cases

    ; Something to spawn?
    ld   a, [wSpawnCount]
    and  a
    jr   nz, .checkIfSafeFrame
    
    ; Otherwise, multiworld command?
    ld   a, [wMWCommand]
    bit  7, a ; bit 7 indicates a command should be executed
    jr   nz, .checkIfSafeFrame

    ; Nothing to do!
    ret
    
.checkIfSafeFrame:
    ; Check if the gameplay is world
    ld   a, [$DB95]
    cp   $0B
    jr   nz, .clearSafeCountAndRet
    ; Check if the world subtype is the normal one
    ld   a, [$DB96]
    cp   $07
    jr   nz, .clearSafeCountAndRet
    ; Check if we are moving between rooms
    ld   a, [$C124]
    and  a
    jr   nz, .clearSafeCountAndRet
    ; Check if link is in a normal walking/swimming state
    ld   a, [$C11C]
    cp   $02
    jr   nc, .clearSafeCountAndRet
    ; Check if a dialog is open
    ld   a, [$C19F]
    and  a
    jr   nz, .clearSafeCountAndRet
    ; Check if interaction is blocked
    ldh  a, [$FFA1]
    and  a
    jr   z, .gameplayIsSafe
.clearSafeCountAndRet:
    xor  a
    ld   [wConsecutiveSafe], a
    ret

.gameplayIsSafe:
    ; Store consecutive safe frames, up to overflow
    ld   a, [wConsecutiveSafe]
    inc  a
    jr   z, .checkSpawnDelay
    ld   [wConsecutiveSafe], a

    ; Check again if something to spawn, if so spawn it this time
    ld   a, [wSpawnCount]
    and  a
    jr   z, .processMWCommand

.checkSpawnDelay:
    ld   a, [wLinkSpawnDelay]
    and  a
    jp   z, .spawnThings
    dec  a
    ld   [wLinkSpawnDelay], a
    ret

.spawnThings:
    ld   a, [wSpawnType]
    and  a
    jr   z, .linkSpawnSlime ; 0 = slime
    dec  a
    jr   z, .linkSpawnCucco ; 1 = cucco

.linkSpawnBomb: ; 2+ = bomb
    ld   a, $02
    ld   e, $08
    call $3B98 ; SpawnNewEntity in range
    ret  c

    call placeRandom

    ld   hl, $C310 ; z pos
    add  hl, de
    ld   [hl], $4F

    ld   hl, $C430 ; wEntitiesOptions1Table
    add  hl, de
    res  0, [hl]
    ld   hl, $C2E0 ; wEntitiesTransitionCountdownTable
    add  hl, de
    ld   [hl], $80
    ld   hl, $C440 ; wEntitiesPrivateState4Table
    add  hl, de
    ld   [hl], $01

    ld   a, $1F
    jr   .finishSpawn

.linkSpawnSlime:
    ld   a, $1B
    ld   e, $08
    call $3B98 ; SpawnNewEntity in range
    ret  c

    ; Place somewhere random
    call placeRandom

    ld   hl, $C310
    add  hl, de
    ld   [hl], $7F

    ld   a, $03
    jr   .finishSpawn

.linkSpawnCucco:
    ld   a, $6C
    ld   e, $04
    call $3B98 ; SpawnNewEntity in range
    ret  c

    ; Place where link is at.
    ld   hl, $C200
    add  hl, de
    ldh  a, [$FF98]
    ld   [hl], a
    ld   hl, $C210
    add  hl, de
    ldh  a, [$FF99]
    ld   [hl], a

    ; Set the "hits till cucco killer attack" much lower
    ld   hl, $C2B0
    add  hl, de
    ld   a, $21
    ld   [hl], a

    ld   a, $07

.finishSpawn:
    ld   hl, wSpawnCount
    dec  [hl]

    ld   b, a
    call GetRandomByte
    and  b
    ld   [wLinkSpawnDelay], a
    ret
    

    ; bit 0: send item (a=sender_slot) (slot 0xff hides dialog)
    ; bit 1: consider receive index for item send and tick up
    ; bit 2: collect location (cd=location_address, e=location_mask) TODO: check dungeon key (mp_b?)
    ; bit 3,4: clear trade item (f=trade_mask)
    ; bit 5: run through item sends for precollected items stored on rom (shouldnt be triggered from client)
    ; bit 6: give items stored in sram
    ; bit 7: no commands happen unless this is set, the gb will unset this bit
    ;        after executing the command allowing for confirmation in client
.processMWCommand:
    ; require an arbitrary number of consecutive safe frames to do anything
    ; mostly for safety in sending death
    ld   a, [wConsecutiveSafe]
    cp   $10
    ret  c

    ld   a, [wMWCommand]
    
    bit  5, a
    jp   nz, .sendPrecollected
    
    bit  6, a
    jp   nz, .sendFromSram

    bit  2, a
    jr   z, .giveItem

    ; collect
    ; bit2=collect, bit3=trade1, bit4=trade2
    ; mpCD=location_address, mpE=location_mask, mpE=trade_mask
    ld   a, [wMWMultipurposeC]
    ld   h, a
    ld   a, [wMWMultipurposeD]
    ld   l, a
    ldh  a, [hMapRoom]
    cp   l
    jr   z, .finish ; might be in current room, abort
    ld   a, [hl]
    ld   b, a
    ld   a, [wMWMultipurposeE] ; location mask
    or   b ; apply mask
    cp   b ; was location already set?
    jr   z, .finish ; if so, abort
    ld   [hl], a

; cut trade mask stuff out for now
; its not really necessary and might be broken atm

    ; TODO when ready for next major version switch to sending index
    ; rather than mask to save room in command block

    ; clear trade item by applying mask in mpF
    ; get trade mask loaded first
;    ld   a, [wMWMultipurposeF]
;    ld   b, a
    ; target wTradeSequenceItem if bit 3 set, otherwise Item2
;    ld   hl, wTradeSequenceItem
;    ld   a, [wMWCommand]
;    bit  3, a
;    jr   z, .applyTradeMask
;    ld   hl, wTradeSequenceItem2
;.applyTradeMask:
;    ld   a, [hl]
;    and  b
;    ld   [hl], a

.giveItem:
    ; bit0=send_item, bit1=consider_recv_index
    ; mpA=sender_slot, mpCD=recv_index_check
    ld   a, [wMWCommand]
    bit  0, a
    jr   z, .finish
    bit  1, a
    jr   z, .afterRecvIndexCheck ; skip index check
    ; check mpCD against recv_index
    ld   a, [wMWMultipurposeC]
    ld   b, a
    ld   a, [wMWRecvIndexHi]
    cp   b
    jr   nz, .finish ; failed check on hi
    ld   a, [wMWMultipurposeD]
    ld   b, a
    ld   a, [wMWRecvIndexLo]
    cp   b
    jr   nz, .finish ; failed check on lo
    ; increment recvindex
    inc  a
    ld   [wMWRecvIndexLo], a
    jr   nz, .afterRecvIndexCheck ; no overflow, done
    ld   a, [wMWRecvIndexHi]
    inc  a
    ld   [wMWRecvIndexHi], a

.afterRecvIndexCheck:
    ld   a, [wMWItemCode]
    ; special case for chest zol item
    cp   $22
    jr   z, StartZolDrop
    ; give item
    ldh  [hActiveEntitySpriteVariant], a
    call GiveItemFromChest
    ; paste item text
    call BuildItemMessage
    ; paste " from "
    ld   hl, SpaceFrom
    call MessageCopyString
    ; paste the player name
    ld   a, [wMWMultipurposeA]
    cp   $FF ; skip message on 0xFF
    jr   z, .finish
    call MessageAddPlayerName
    ld   a, $C9
    call OpenDialogInTable0

.finish:
    ld   hl, wMWCommand
    bit  5, [hl]
    ret  nz
    bit  6, [hl]
    ret  nz
    res  7, [hl]
    ret

.sendPrecollected:
    ld   a, [wMWRecvIndexHi]
    ld   [wMWMultipurposeC], a
    ld   b, a
    ld   a, [wMWRecvIndexLo]
    ld   [wMWMultipurposeD], a
    ld   c, a
    ld   hl, PrecollectedItemIds
    add  hl, bc
    ld   a, [hl]
    ld   [wMWItemCode], a
    cp   $FF ; indicates end of precollected block
    jr   nz, .giveItem
    ld   hl, wMWCommand
    res  5, [hl]
    jr   .finish

.sendFromSram:
    ; TODO
    ld   hl, wMWCommand
    res  6, [hl]
    jr   .finish


GiveDeath:
    ld   a, [wHasMedicine]
    ; set health and health loss to a
    ; instant kill if no medicine
    ; kill with damage if medicine (to trigger medicine)
    ld   [$DB5A], a ; wHealth
    ld   [$DB94], a ; wSubtractHealthBuffer
    ; set health gain to zero
    xor  a
    ld   [$DB93], a ; wAddHealthBuffer
    ret
StartZolDrop:
    ld   a, $05
    ld   [wSpawnCount], a
    xor  a
    ld   [wSpawnType], a
    ;ld   a, $1D ; JINGLE_WRONG_ANSWER
    ;ldh  [$FFF2], a ; hJingle
    ret
SpecialSlimeStorm:
    ld   a, $20
    ld   [wSpawnCount], a
    xor  a
    ld   [wSpawnType], a
    ret
SpecialBombDrop:
    ld   a, $10
    ld   [wSpawnCount], a
    ld   a, $02
    ld   [wSpawnType], a
    ret
SpecialCuccoParty:
    ld   a, $20
    ld   [wSpawnCount], a
    ld   a, $01
    ld   [wSpawnType], a
    ret
SpecialPieceOfPower:
    ; Give the piece of power and the music
    ld   a, $01
    ld   [$D47C], a
    ld   a, $27
    ld   [$D368], a
    ld   a, $49
    ldh  [$FFBD], a
    ldh  [$FFBF], a
    ret
SpecialHealth:
    ; Regen all health
    ld   hl, $DB93
    ld   [hl], $FF
    ret
SpecialHealOne:
    ld   hl, $DB93
    ld   [hl], $04
    ret

placeRandom:
    ; Place somewhere random
    ld   hl, $C200
    add  hl, de
    call GetRandomByte ; random number
    and  $7F
    add  a, $08
    ld   [hl], a
    ld   hl, $C210
    add  hl, de
    call GetRandomByte ; random number
    and  $3F
    add  a, $20
    ld   [hl], a
    ret

