# Skema Model Katalog HOT51 PRO 1.1.599

Diekstrak statis dari `class_defs` DEX pada 2026-12-11 tanpa menjalankan APK dan tanpa login. Ini nama field model di kode, bukan sampel data live dan bukan bukti endpoint-nya bisa diakses. Model bank, wallet, member, dan keuangan sengaja tidak dimasukkan. Nama field yang berbau kredensial (password, txPin, pin, token, secret) disaring keluar dari dokumen ini dan dari `scripts/extract_models.py`, jadi regenerasi tidak akan memasukkannya lagi; penyaringan ini dicatat terbuka, bukan disembunyikan diam-diam.

## Ringkasan angka

- Kelas aplikasi terpetakan: 8.101
- Kelas model katalog di dokumen ini: 55

## `AnchorCardBean` (2 field)

`anchorCard`, `anchorId`

## `AnchorInfoDetailsModel` (35 field, nama field sensitif disaring)

`age`, `anchorGender`, `area`, `avatarUrl`, `backgroundUrl`, `banned`, `bannedRemark`, `birthday`, `card`, `constellation`, `createTime`, `defaultInviteCode`, `enabled`, `familyHeadId`, `familyId`, `familyName`, `fans`, `giftRatio`, `height`, `id`, `introduction`, `isLiving`, `labelIds`, `language`, `lastLoginTime`, `liveTimes`, `lowerLevels`, `merchantId`, `merchantName`, `nativeLand`, `nickname`, `realName`, `totalAssets`, `username`, `weight`

## `AnchorPhotoAlbumModel` (7 field)

`anchorId`, `avatar`, `background`, `id`, `merchantId`, `photoUrl`, `sort`

## `AnchorRewardBean` (5 field)

`amount`, `giftAmount`, `msg`, `needAnimation`, `time`

## `AnnouncementModel` (2 field)

`description`, `languageCode`

## `AppUpdateModel` (7 field)

`browserLuujy`, `customerService`, `luujy`, `maintainContent`, `status`, `updateContent`, `updateType`

## `GiftBean` (18 field)

`giftCount`, `giftId`, `giftImg`, `giftName`, `giftRank`, `headImg`, `isBarrage`, `isNewData`, `nickName`, `num`, `rowBeanJson`, `rowsBean`, `stopTime`, `timeStamp`, `totalGiftSum`, `uid`, `userRole`, `vip`

## `GiftPackageModel` (9 field)

`activityName`, `amountTotal`, `awardId`, `giftPackageList`, `id`, `isDisplayed`, `isPopUp`, `rechargeAmount`, `status`

## `HomeBannerModel` (26 field)

`activityId`, `activityStatus`, `anchorId`, `createTime`, `displayOrder`, `enabled`, `endTime`, `gameId`, `gameName`, `gameType`, `gameUrl`, `id`, `imageUrl`, `isH5Game`, `jumpType`, `jumpUrl`, `jumpUrlType`, `languageUrl`, `merchantId`, `platformId`, `showType`, `startTime`, `title`, `uJumpType`, `uJumpUrl`, `updateTime`

## `HomeBannerModelList` (1 field)

`list`

## `HomeFrontPageConfig` (5 field)

`backgroundColor`, `backgroundUrl`, `defaultBg`, `functionList`, `iconType`

## `HomeGameTitleType` (1 field)

`type`

## `HomeHeaderModel` (3 field)

`color`, `eye`, `isLogin`

## `HomeHotBean` (8 field)

`gid`, `itid`, `iu`, `ln`, `pid`, `sn`, `st`, `wu`

## `HomeHotGameModel` (13 field)

`barge`, `displayName`, `gameConfigId`, `gameId`, `gameUrl`, `iconUrl`, `id`, `isEnabled`, `isH5`, `nameJson`, `platformId`, `showType`, `tag`

## `HomeHotGameModelList` (1 field)

`list`

## `HomeHotGameTitle` (1 field)

`type`

## `HomeLivesList` (1 field)

`list`

## `HomeModel` (4 field)

`appTopMenuDTO`, `gameJsonDto`, `homeNoticeDTOS`, `uploadRecordDTO`

## `HomeNewModel` (3 field)

`frontPageConfigViewDTO`, `gameJsonDto`, `homeNoticeDTOS`

## `HomeNewsBean` (8 field)

`amount`, `content`, `messageNum`, `operateTime`, `operateType`, `sid`, `title`, `type`

## `HomeNewsModel` (2 field)

`latestNewsList`, `messageNum`

## `HomeNoticeDataList` (2 field)

`list`, `refresh`

## `HomeNotificationModel` (4 field)

`activityNotice`, `onlineService`, `platformNotice`, `transactMessage`

## `HomeTitleModel` (8 field)

`menu1Enabled`, `menu1SuffixEnabled`, `menu1Title`, `menu1Url`, `menu2Enabled`, `menu2SuffixEnabled`, `menu2Title`, `menu2Url`

## `LanguageData` (6 field)

`code`, `displayName`, `iconUrl`, `isChecked`, `languageCultureName`, `languageName`

## `LanguageUrlData` (1 field)

`url`

## `LiveActivityModel` (11 field)

`activityDetailsUrl`, `award`, `awardBig`, `conditions`, `conditionsBig`, `conditionsType`, `flag`, `id`, `progress`, `progressBig`, `type`

## `LiveActivityProressEvent` (2 field)

`amount`, `conditionsType`

## `LiveAllGameModel` (8 field)

`area`, `gameId`, `gameName`, `gameUrl`, `imgUrl`, `multiplayer`, `nameJson`, `showType`

## `LiveChatBean` (35 field)

`ANCHOR_TIP_OPENED`, `ANCHOR_TIP_USER_SEND`, `CUSTOMIZE_DAN_MU`, `FOCUS`, `GAME`, `GIFT`, `INTO_LIVE_ROOM`, `LIVE_ACTIVITY`, `LIVE_INTERACTIVE_GAME`, `LUCKY_SPIN_WHEEL_INTERACTIVE_OPEN`, `LUCKY_SPIN_WHEEL_WIN`, `MESSAGE`, `REWARD`, `SYSTEM`, `TOY_INTERACTION`, `WIN`, `amount`, `area`, `cmd`, `code`, `followBet`, `gArea`, `gameId`, `gameName`, `giftRank`, `itemType`, `keyboard`, `level`, `lvImg`, `message`, `nickname`, `rate`, `type`, `uid`, `userRole`

## `LiveConditionData` (8 field)

`age`, `bmi`, `country`, `game`, `gender`, `hd`, `label`, `lang`

## `LiveConditionType` (9 field)

`$VALUES`, `AGE`, `BMI`, `COUNTRY`, `GAME`, `GENDER`, `INTERACT`, `LABEL`, `LANGUAGE`

## `LiveConstants` (5 field)

`PAY_TYPE_EVENT_FEE`, `PAY_TYPE_FREE`, `PAY_TYPE_MINUTE_FEE`, `PAY_TYPE_PASSWORD_EVENT_FEE`, `PAY_TYPE_PASSWORD_MINUTE_FEE`

## `LiveExtensionsKt` (2 field)

`gson`, `screenWidth`

## `LiveFilterAreaData` (9 field)

`checked`, `code`, `currencyCode`, `currencySymbol`, `defaultLanguage`, `flag`, `isEnabled`, `name`, `timeZone`

## `LiveFilterGameData` (8 field)

`current`, `hitCount`, `optimizeCountSql`, `pages`, `records`, `searchCount`, `size`, `total`

## `LiveLabelModel` (4 field)

`enabled`, `id`, `isChecked`, `labelName`

## `LiveQuickCondition` (4 field)

`code`, `name`, `num`, `type`

## `LiveRoomBean` (26 field)

`aid`, `anchorId`, `area`, `attendance`, `commend`, `coverUrl`, `duration`, `fees`, `filterCode`, `filterType`, `fromWhere`, `goodId`, `goodName`, `income`, `inviteCode`, `isValid`, `isVirtual`, `labelId`, `present`, `price`, `realnumber`, `roomId`, `searchText`, `sid`, `videoAddress`, `videoName`

## `LiveStreamChangeModel` (2 field)

`cmd`, `result`

## `LiveStreamRateModel` (4 field)

`codeRate`, `iconUrl`, `isChecked`, `vipGrade`

## `LiveStreamTimeConfig` (4 field)

`continueWatch`, `isTimeOut`, `liveId`, `remainingTime`

## `LiveSwitchCrModel` (2 field)

`pullAddress`, `pullAddress265`

## `LiveVodRateModel` (2 field)

`isChecked`, `rate`

## `LivesModel` (5 field)

`current`, `orders`, `pages`, `records`, `total`

## `PkAnchorInfoModel` (7 field)

`anchorId`, `area`, `avatarUrl`, `care`, `fansNum`, `introduction`, `nickname`

## `RankingModel` (27 field)

`amount`, `amountBig`, `anchorId`, `gameId`, `gameName`, `gameType`, `gameUrl`, `headPortrait`, `id`, `isH5Game`, `itemPosition`, `jumpType`, `jumpUrl`, `living`, `memberId`, `nickName`, `platformId`, `ranking`, `showType`, `totalBetNum`, `type`, `vipImg`, `vipLevel`, `vipName`, `winNum`, `winRate`, `winRateBig`

## `RoomInfoBean` (26 field)

`anchorTotalSum`, `circular`, `circularTime`, `connectAnchorIcon`, `connectAnchorId`, `connectAnchorNickName`, `connectStart`, `connectStatus`, `flvStreamUrl`, `forbidLevel`, `isVoiceChatting`, `mute`, `notice`, `now`, `pkEnd`, `pkInfo`, `pkReply`, `pkType`, `rate`, `rtmpStreamUrl`, `streamId`, `totalBetAmount`, `totalGiftSum`, `toyList`, `usdtTotalGiftSum`, `voiceChatUsersList`

## `RoomUsersBean` (2 field)

`totalUser`, `userList`

## `SearchGameData` (17 field)

`displayOrder`, `gameConfigId`, `gameId`, `gameName`, `gameUrl`, `id`, `imgUrl`, `isEnabled`, `isForYou`, `isH5`, `merchantId`, `name`, `nameJson`, `parentId`, `platformId`, `platformName`, `showType`

## `SearchGameDataNew` (7 field)

`gameId`, `gameUrl`, `imgUrl`, `isH5`, `name`, `platformId`, `showType`

## `SearchGameDataRsp` (2 field)

`pages`, `records`

## `SearchKey` (2 field)

`keyword`, `labelId`

## `TipStatusChangedBean` (2 field)

`cmd`, `result`
