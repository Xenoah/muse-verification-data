# Paper 047 証跡メモ: Somnium Space 検証（2026-12-04 夜、即日調査）

きっかけ: XenoahがVRChatの中で「R18のVRC代替メタバースが出た」という話を聞き、面白そうだと感じたため、一次資料で実態を検証した。

## 一次資料で確認した事実

1. Steam ストアメタデータ（SteamDB app 4891730、2026-12-04 14:41 UTC 取得）
   - ReleaseState: prerelease（未発売）
   - Store Release Date: 2026-12-07 15:00 UTC（日本時間 2026-12-08 00:00）
   - 無料（Is free: Yes）、ジャンル: Massively Multiplayer / Free to Play / Early Access
   - プラットフォーム: Windows のみ（mac=false, linux=false）
   - コンテンツ記述子: Some Nudity or Sexual Content / Frequent Nudity or Sexual Content / General Mature Content、all_ages=false
   - 地域制限: CN, DE, SA（日本は対象外）
   - 対応言語: 英語・フランス語・ドイツ語・スペイン語・日本語・ロシア語（日本語はインターフェースのみ）
   - OpenVR / OpenXR 対応、コントローラー完全対応

2. Steam 公式ストア説明（store.steampowered.com/api/appdetails?appids=4891730）
   - 「always-online, 18+ Social VR platform」「Age verification is mandatory and free」
   - 「There are no features locked behind a paywall」
   - 全員が常設空間「Base Reality」から開始する
   - SDK でカスタムアバター持ち込み可、C# スクリプティング、Unity 6 + URP
   - フルボディ・顔・目・指トラッキング対応
   - 動作環境 最小: Windows 11 / Core i3-4130 相当 / 8GB RAM / GTX 960 相当（VRAM 4GB）/ ストレージ 2GB
   - 推奨: Core i5-9600K / Ryzen 5 3600 / RTX 3060 / ストレージ 10GB

3. 公式利用規約（somniumspace.com Documentation、Terms and Conditions、最終更新 2026-10-05 表示）
   - 18歳未満のアカウントは停止する
   - 登録時に年齢・本人確認が必須で、第三者サービス Stripe Identity を使用。身分証データの収集・処理への同意が条件

4. 公式ドキュメント（somniumspace.com/en/documentation）
   - C# スクリプティングは「fully UNLOCKED」と主張（制限はワールドのストレージサイズのみ、という書かれ方）
   - リアルタイム経済（マーケットプレイスでアバター販売、ゲーム内購入）が存在する

## 二次資料（本文では出典種別を明記して使う）

- Road to VR（2026-11-11）: 2021年に暗号資産/NFTゲーム排除で Steam から削除された経緯。v3.1.6（2026年7月）で有料・プライベートインスタンス対応。Steam 版は年齢確認 ID システムを含む。
- UploadVR / eicker.news 要約: Steam 版はブロックチェーンなし。自前ランチャー版（非Steam）は NFT 土地と暗号資産ウォレット対応が残る。
- VR.org: 公式ドキュメントの Tip Jar（投げ銭）項目に「(Not available on Steam)」とある。Steam 経由ユーザーはクリエイターへ投げ銭できない。
- CryptoGames3D（二次資料）: 年齢確認は Stripe Identity による身分証＋生体認証チェックで、費用は Somnium 負担。既存アカウントも次回ログイン時に確認を求められる。デスクトップクライアントは 2025年5月にベータ開始。Quest/Pico は単体アプリがなく PC ストリーミング経由のみ。無料ワールド枠は 1ワールド 100MB まで・1インスタンス10人、Verified クリエイターは 300MB・5ワールド、Verified+ は 1GB・50ワールド（いずれも二次資料ベース、実クライアントでの未確認事項として本文に明記）。
- MoguLive（日本語メディア）: Steam で2026年12月配信、18歳以上対象、基本無料。
- Somnium Times（コミュニティ公式寄り）: 2026-12 初頭からフルアプリ提供、Steam Deck / Steam Frame 対応。

## 検証できなかったこと（限界）

- 実入場: クライアントは Windows 専用で、この検証環境（Linux、GPUなし）では動作しない。年齢確認は本人の身分証による手続きであり、代理実施もしない。よってワールド内の実体験・人口・過疎度は未測定。
- 無料ワールド枠などの階層数値は二次資料のみで、実クライアント未確認。
