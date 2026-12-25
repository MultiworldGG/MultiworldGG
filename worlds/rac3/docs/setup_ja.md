# ラチェット＆クランク3 MultiworldGGセットアップガイド

このガイドでは、『ラチェット＆クランク3』をMultiworldGGで遊ぶための準備と接続方法を説明します。

## 必要なもの

- 最新版の[MultiworldGG](https://github.com/MultiworldGG/MultiworldGG/releases)
- Archipelagoを使用する場合のみ、最新版の[ラチェット＆クランク3のAPWorld](https://github.com/Taoshix/Archipelago-RaC3/releases)
- [PCSX2](https://pcsx2.net/downloads/)。接続に使うPINE機能に対応したv1.7以降が必要です。最新版の安定版をおすすめします。
- 『ラチェット＆クランク3』のISOイメージ。日本版（`SCPS-15084`）、北米版（`SCUS-97353`）、欧州・オーストラリア版（`SCES-52456`
  ）に対応しています。 **他のMODのパッチを適用していないISOイメージを使用してください。**
  ただし、オンライン対戦用のDNAS-Patchは適用していても問題ありません。 **日本語で遊ぶ方には、日本版（`SCPS-15084`
  ）をおすすめします。**
  日本版でも、Archipelagoのアイテム名や、アイテムを送受信したときに表示されるゲーム内通知は英語です。
  その他のバージョンの対応状況は、このページの下にあるFAQをご確認ください。

## APWorldのインストール

MultiworldGGにはラチェット＆クランク3が含まれています。以下の手順はArchipelagoを使用する場合のみ必要です。

1. [GitHubのリリースページ](https://github.com/Taoshix/Archipelago-RaC3/releases)から`rac3.apworld`をダウンロードします。
2. `rac3.apworld`をダブルクリックして、お使いのArchipelagoにインストールします。
3. Archipelagoのランチャーを再起動します。

## PCSX2の設定

1. PCSX2の「ツール（Tools）」で「詳細設定を表示（Show Advanced Settings）」にチェックを入れます。
2. 「システム（System）」→「設定（Settings）」→「詳細（Advanced）」タブの「PINE 設定（PINE Settings）」を開きます。
3. 「有効化（Enable）」にチェックを入れ、「スロット（Slot）」が `28011` になっていることを確認します。

設定後はPCSX2を再起動してください。

## YAMLファイルの設定

### YAMLファイルとは？

YAMLファイルには、ジェネレーターがゲームを生成するときに使う設定が入っています。
マルチワールドではプレイヤーごとにYAMLファイルを用意します。同じマルチワールドに参加するプレイヤー同士でも、
それぞれ好きな設定で遊べます。

### YAMLファイルの入手方法

[ラチェット＆クランク3の設定ページ](/games/Ratchet%20and%20Clank%203/player-options)で設定を選んで、YAMLファイルを作成できます。
MultiworldGG Launcherの「Options Creator」でも、画面上で設定を選んでYAMLファイルを書き出せます。
テキストエディターで編集したい場合は、同じランチャーの「Generate Template Options」でひな形を生成できます。

### マルチワールドの生成とホスト

自分でゲームをホストする場合の手順です。ソロでも複数人でも同じ手順で進められます。

1. 参加者全員のYAMLファイルを集めます。
    - Archipelago Launcherの「Browse Files」を選び、`Players`フォルダーを開きます。
    - 各プレイヤーのYAMLファイルを`Players`フォルダーに入れます。
2. Archipelago Launcherの「Generate」を選び、マルチワールドを生成します。
    - 生成されたZIPファイルは`output`フォルダーに保存されます。
3. オンラインでホストする場合は、`output`
   フォルダーのZIPファイルを[Archipelagoのアップロードページ](/uploads)にアップロードします。
    - ローカルでホストする場合は、Archipelago Launcherの「Host」を選び、`output`フォルダーのZIPファイルを指定します。

### マルチワールドのサーバーに接続

1. PCSX2を起動し、『ラチェット＆クランク3』を起動します。
2. Archipelago LauncherからRatchet and Clank 3 Clientを起動します。
    - アドレス欄にサーバーの接続先（例 `multiworld.gg:51780`、`localhost:38281`）を入力します。
      続いてクライアントに、YAMLファイルで指定したプレイヤー名（例 `Player1`）を入力します。
    - 初回は、ゲームのメインメニューから「New Game（ニューゲーム）」を選び、使いたいセーブスロットを選択します。
      オープニングムービーを最後まで見るか、スキップしてください。ゲームを始める前にクライアントを接続した場合は、
      プレイできる状態になるとアイテムが届きます。
    - 外見のカスタマイズを反映するには、ポーズメニューのオプションから、使っているセーブスロットを読み込み直してください。
      フェニックス号（Starship Phoenix）のアーマーショップに立ち寄っても反映されます。スキンメニューで外見を
      上書きしてしまった場合は、フェニックス号のシップショップ、アーマーショップの順に立ち寄ると再適用されます。
    - 前回の続きから遊ぶ場合は、同じサーバーに再接続し、前回使ったセーブデータを読み込んでください。

## トラブルシューティング

よくある問題については、[FAQ（英語）](https://github.com/Taoshix/Archipelago-RaC3/blob/staging/worlds/rac3/docs/frequently_asked_questions_Rac3_en.md)
をご確認ください。

さらにサポートが必要な場合は、[ArchipelagoのDiscordサーバー](https://discord.gg/archipelago)に参加し
`Custom Games N-Z`カテゴリーの`#ratchet-and-clank-3`チャンネルで質問してください。
