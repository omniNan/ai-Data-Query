# SQLite 数据库结构文档

## 表: `AccountInfo`：账户信息

| 序号 | 字段名                  | 类型         | 说明                    |
| ---- | ----------------------- | ------------ | ----------------------- |
| 0    | evidenceId              | varchar(128) | 检材ID/取证编号         |
| 1    | app_name                | char(40)     | 应用程序名称            |
| 2    | app_type                | char(40)     | 应用程序类型            |
| 3    | account                 | char(64)     | 账号                    |
| 4    | account_id              | varchar(64)  | 账号ID                  |
| 5    | regis_nickname          | varchar(256) | 注册昵称                |
| 6    | Vip_nickname            | varchar(256) | VIP昵称                 |
| 7    | password                | varchar(256) | 密码                    |
| 8    | fans_counter            | INTEGER      | 粉丝数量                |
| 9    | follow_counter          | INTEGER      | 关注数量                |
| 10   | message_counter         | INTEGER      | 消息数量                |
| 11   | privacy_message_counter | INTEGER      | 私信数量                |
| 12   | install_time            | bigint       | 安装时间                |
| 13   | url                     | TEXT         | 主页链接/URL            |
| 14   | area                    | char(3)      | 地区                    |
| 15   | city_code               | varchar(64)  | 城市代码                |
| 16   | fixed_phone             | varchar(32)  | 固定电话                |
| 17   | msisdn                  | varchar(32)  | 手机号码(MSISDN)        |
| 18   | email_account           | varchar(64)  | 电子邮箱账号            |
| 19   | certificate_type        | char(50)     | 证件类型                |
| 20   | certificate_code        | char(128)    | 证件号码                |
| 21   | sexcode                 | char(1)      | 性别代码                |
| 22   | age                     | INTEGER      | 年龄                    |
| 23   | postal_address          | varchar(256) | 通讯地址                |
| 24   | postal_code             | char(6)      | 邮政编码                |
| 25   | occupation_name         | varchar(128) | 职业名称                |
| 26   | blood_type              | char(1)      | 血型                    |
| 27   | name                    | varchar(64)  | 真实姓名                |
| 28   | sign_name               | TEXT         | 个性签名                |
| 29   | personal_desc           | TEXT         | 个人简介                |
| 30   | reg_city                | varchar(256) | 注册城市                |
| 31   | graduateschool          | varchar(256) | 毕业院校                |
| 32   | zodiac                  | varchar(64)  | 生肖                    |
| 33   | constellation           | varchar(64)  | 星座                    |
| 34   | birthday                | char(32)     | 生日                    |
| 35   | delete_status           | char(2)      | 删除状态(如0正常,1删除) |
| 36   | delete_time             | bigint       | 删除时间                |
| 37   | current_city            | varchar(256) | 当前城市                |
| 38   | lat                     | varchar(256) | 纬度                    |
| 39   | lng                     | varchar(256) | 经度                    |
| 40   | home_address            | varchar(512) | 家庭地址                |
| 41   | company_address         | varchar(512) | 公司地址                |
| 42   | latest_login_time       | bigint       | 最近登录时间            |
| 43   | avatar                  | varchar(255) | 头像路径/链接           |
| 44   | province                | varchar(256) | 省份                    |
| 45   | establish_time          | bigint       | 创建/注册时间           |
| 46   | height                  | varchar(32)  | 身高                    |
| 47   | country                 | varchar(32)  | 国家                    |
| 48   | education_background    | varchar(32)  | 学历背景                |
| 49   | bankInfo                | varchar(512) | 银行卡信息              |
| 50   | signDevice              | varchar(512) | 登录设备信息            |
| 51   | mail_sign               | varchar(255) | 邮件签名                |

## 表: `AppInstallInfo`：安装应用信息

| 序号 | 字段名                | 类型         | 说明                    |
| ---- | --------------------- | ------------ | ----------------------- |
| 0    | bundleID              | varchar(64)  | 应用包名(Bundle ID)     |
| 1    | icon                  | BLOB         | 应用图标                |
| 2    | DeviceBasedVPP        | varchar(128) | 基于设备的VPP许可       |
| 3    | artistName            | varchar(128) | 开发者/艺术家名称       |
| 4    | AppleID               | varchar(64)  | 购买账号(Apple ID)      |
| 5    | purchaseDate          | varchar(64)  | 购买日期                |
| 6    | gameCenterEnabled     | varchar(16)  | 是否启用Game Center     |
| 7    | gameCenterEverEnabled | varchar(16)  | 是否曾启用过Game Center |
| 8    | genre                 | varchar(32)  | 应用类别                |
| 9    | version               | varchar(32)  | 应用版本                |
| 10   | sourceApp             | varchar(32)  | 来源应用                |
| 11   | messagexExtension     | varchar(16)  | iMessage扩展支持        |
| 12   | sideLoad              | varchar(16)  | 是否为侧载应用          |
| 13   | releaseDate           | varchar(32)  | 发布日期                |
| 14   | installDate           | varchar(16)  | 安装日期                |
| 15   | auto_download         | varchar(16)  | 自动下载标识            |
| 16   | purchased_redownload  | varchar(16)  | 购买后重新下载标识      |
| 17   | isFactoryInstall      | varchar(16)  | 是否为出厂预装          |

## 表: `FriendInfo`：好友信息

| 序号 | 字段名               | 类型         | 说明         |
| ---- | -------------------- | ------------ | ------------ |
| 0    | evidenceId           | varchar(128) | 检材ID       |
| 1    | app_name             | char(40)     | 应用名称     |
| 2    | account_id           | char(64)     | 归属账号ID   |
| 3    | app_type             | char(40)     | 应用类型     |
| 4    | account              | varchar(64)  | 归属账号     |
| 5    | friend_id            | varchar(64)  | 好友ID       |
| 6    | friend_account       | varchar(256) | 好友账号     |
| 7    | friend_nickname      | varchar(256) | 好友昵称     |
| 8    | friend_group         | varchar(128) | 好友分组     |
| 9    | friend_remark        | varchar(64)  | 好友备注     |
| 10   | url                  | TEXT         | 好友主页链接 |
| 11   | weibo_follow_type    | char(1)      | 微博关注类型 |
| 12   | area                 | char(3)      | 地区         |
| 13   | city_code            | char(10)     | 城市代码     |
| 14   | fixed_phone          | varchar(32)  | 固定电话     |
| 15   | msisdn               | varchar(32)  | 手机号码     |
| 16   | email_account        | varchar(64)  | 电子邮箱     |
| 17   | certificate_type     | char(3)      | 证件类型     |
| 18   | certificate_code     | char(128)    | 证件号码     |
| 19   | sexcode              | char(1)      | 性别代码     |
| 20   | age                  | INTEGER      | 年龄         |
| 21   | postal_address       | varchar(256) | 通讯地址     |
| 22   | postal_code          | char(6)      | 邮政编码     |
| 23   | occupation_name      | varchar(128) | 职业名称     |
| 24   | blood_type           | char(1)      | 血型         |
| 25   | name                 | varchar(64)  | 真实姓名     |
| 26   | sign_name            | TEXT         | 个性签名     |
| 27   | personal_desc        | TEXT         | 个人简介     |
| 28   | reg_city             | varchar(256) | 注册城市     |
| 29   | graduateschool       | varchar(256) | 毕业院校     |
| 30   | zodiac               | varchar(64)  | 生肖         |
| 31   | constellation        | varchar(64)  | 星座         |
| 32   | birthday             | char(32)     | 生日         |
| 33   | delete_status        | char(2)      | 删除状态     |
| 34   | delete_time          | bigint       | 删除时间     |
| 35   | current_city         | varchar(128) | 当前城市     |
| 36   | home_address         | varchar(512) | 家庭地址     |
| 37   | company_address      | varchar(512) | 公司地址     |
| 38   | latest_login_time    | long         | 最新登录时间 |
| 39   | province             | varchar(12)  | 省份         |
| 40   | avatar               | varchar(255) | 头像         |
| 41   | establish_time       | bigint       | 添加好友时间 |
| 42   | height               | varchar(32)  | 身高         |
| 43   | country              | varchar(32)  | 国家         |
| 44   | education_background | varchar(32)  | 学历         |
| 45   | contactsType         | INT          | 联系人类型   |
| 46   | involvePeople        | INT          | 涉案人员标识 |

## 表: `GroupInfo`：群组信息

| 序号 | 字段名                | 类型         | 说明            |
| ---- | --------------------- | ------------ | --------------- |
| 0    | evidenceId            | varchar(128) | 检材ID          |
| 1    | app_type              | char(40)     | 应用类型        |
| 2    | app_name              | char(40)     | 应用名称        |
| 3    | account_id            | varchar(64)  | 归属账号ID      |
| 4    | account               | varchar(64)  | 归属账号        |
| 5    | session_type          | char(40)     | 会话类型        |
| 6    | group_name            | varchar(128) | 群组名称        |
| 7    | group_num             | varchar(128) | 群组ID/群号     |
| 8    | friend_id             | varchar(64)  | 群主/相关好友ID |
| 9    | friend_account        | varchar(64)  | 群主账号        |
| 10   | group_owner_nickname  | varchar(256) | 群主昵称        |
| 11   | group_member_count    | INTEGER      | 群成员数量      |
| 12   | group_max_member_cout | INTEGER      | 最大成员数量    |
| 13   | group_notice          | TEXT         | 群公告          |
| 14   | group_description     | TEXT         | 群描述          |
| 15   | delete_status         | char(2)      | 删除状态        |
| 16   | delete_time           | bigint       | 删除时间        |
| 17   | friend_remark         | varchar(128) | 本机对该群备注  |
| 18   | group_establish_time  | bigint       | 建群时间        |
| 19   | avatar                | varchar(255) | 群头像          |
| 20   | contactsType          | INT          | 联系人类型      |
| 21   | involveGroup          | INT          | 涉案群组标识    |

## 表: `GroupMsgInfo`：群聊信息

| 序号 | 字段名               | 类型         | 说明                    |
| ---- | -------------------- | ------------ | ----------------------- |
| 0    | evidenceId           | varchar(128) | 检材ID                  |
| 1    | app_type             | char(40)     | 应用类型                |
| 2    | app_name             | char(40)     | 应用名称                |
| 3    | account_id           | varchar(64)  | 本机账号ID              |
| 4    | account              | varchar(64)  | 本机账号                |
| 5    | session_type         | char(40)     | 会话类型                |
| 6    | group_num            | varchar(128) | 群号/群ID               |
| 7    | group_name           | varchar(128) | 群名称                  |
| 8    | friend_id            | varchar(64)  | 消息发送者ID            |
| 9    | friend_account       | varchar(64)  | 消息发送者账号          |
| 10   | friend_nickname      | varchar(128) | 消息发送者昵称          |
| 11   | orginal_content_type | varchar(16)  | 原始消息类型            |
| 12   | content_type         | varchar(16)  | 统一转换消息类型        |
| 13   | content              | longtext     | 消息正文内容            |
| 14   | send_time            | bigint       | 发送时间                |
| 15   | local_action         | char(2)      | 收发标志(如1发送/2接收) |
| 16   | talk_id              | varchar(32)  | 会话标识ID              |
| 17   | delete_status        | char(2)      | 删除状态                |
| 18   | delete_time          | bigint       | 删除时间                |
| 19   | longitude            | varchar(10)  | 经度信息(如果有位置)    |
| 20   | latitude             | varchar(10)  | 纬度信息(如果有位置)    |
| 21   | trans_audio_path     | TEXT         | 语音转文字文件路径      |
| 22   | trans_audio_status   | char(2)      | 语音转文字状态          |
| 23   | above_sealevel       | varchar(255) | 海拔高度                |
| 24   | media_attach_type    | varchar(255) | 媒体附件类型            |
| 25   | media_attach_path    | varchar(255) | 媒体附件路径            |
| 26   | involveExplain       | varchar(256) | 涉案关联说明            |

## 表: `MediaInfo`：相册信息

| 序号 | 字段名                | 类型         | 说明                  |
| ---- | --------------------- | ------------ | --------------------- |
| 0    | file_path             | varchar(512) | 媒体文件路径          |
| 1    | albumTitle            | varchar(256) | 所属相册名称          |
| 2    | file_name             | varchar(128) | 文件名                |
| 3    | kind                  | varchar(20)  | 媒体类别(如图片/视频) |
| 4    | has_adjustments       | varchar(20)  | 是否有编辑调整        |
| 5    | adjustments_file_path | TEXT         | 调整后的文件路径      |
| 6    | saved_asset_type      | varchar(32)  | 保存资产类型          |
| 7    | meta                  | TEXT         | 媒体元数据            |
| 8    | exif                  | TEXT         | EXIF信息(拍摄数据等)  |
| 9    | thumbnail_path        | varchar(512) | 缩略图路径            |

## 表: `PrivateMsgInfo`：各个聊天应用信息

| 序号 | 字段名               | 类型         | 说明               |
| ---- | -------------------- | ------------ | ------------------ |
| 0    | evidenceId           | varchar(128) | 检材ID             |
| 1    | app_type             | char(40)     | 应用类型           |
| 2    | app_name             | char(40)     | 应用名称           |
| 3    | account_id           | varchar(64)  | 本机账号ID         |
| 4    | account              | varchar(64)  | 本机账号           |
| 5    | regis_nickname       | varchar(256) | 注册昵称           |
| 6    | friend_id            | varchar(64)  | 聊天对象ID         |
| 7    | friend_account       | varchar(64)  | 聊天对象账号       |
| 8    | friend_nickname      | varchar(64)  | 聊天对象昵称       |
| 9    | friend_remark        | varchar(64)  | 聊天对象备注       |
| 10   | orginal_content_type | varchar(16)  | 原始内容类型       |
| 11   | content_type         | varchar(16)  | 统一内容类型       |
| 12   | content              | TEXT         | 消息正文           |
| 13   | send_time            | long         | 收发时间           |
| 14   | local_action         | char(2)      | 收发标志           |
| 15   | talk_id              | varchar(32)  | 会话标识           |
| 16   | delete_status        | char(2)      | 删除状态           |
| 17   | isfriend             | char(2)      | 双方是否为好友     |
| 18   | delete_time          | bigint       | 删除时间           |
| 19   | longitude            | varchar(10)  | 经度               |
| 20   | latitude             | varchar(10)  | 纬度               |
| 21   | above_sealevel       | varchar(255) | 海拔               |
| 22   | media_attach_type    | varchar(255) | 媒体附件类型       |
| 23   | media_attach_path    | varchar(255) | 媒体附件路径       |
| 24   | trans_audio_status   | char(2)      | 语音转文本状态     |
| 25   | trans_audio_path     | TEXT         | 语音转文本文件路径 |
| 26   | primsg_type          | varchar(255) | 私信分类           |
| 27   | primsg_unified_type  | varchar(255) | 统一私信分类       |
| 28   | involveExplain       | varchar(256) | 涉案关联说明       |

## 表: `TrafficMsgInfo`：出行信息

| 序号 | 字段名          | 类型         | 说明       |
| ---- | --------------- | ------------ | ---------- |
| 0    | evidenceId      | varchar(128) | 检材ID     |
| 1    | app_type        | char(20)     | 应用类型   |
| 2    | app_name        | char(40)     | 应用名称   |
| 3    | account         | varchar(64)  | 本机账号   |
| 4    | account_id      | varchar(64)  | 本机账号ID |
| 5    | regis_nickname  | varchar(256) | 注册昵称   |
| 6    | friend_account  | varchar(64)  | 对方账号   |
| 7    | friend_id       | varchar(64)  | 对方ID     |
| 8    | friend_nickname | varchar(64)  | 对方昵称   |
| 9    | content         | TEXT         | 消息内容   |
| 10   | send_time       | bigint       | 发送时间   |
| 11   | talk_id         | varchar(64)  | 会话ID     |
| 12   | conversation_id | varchar(64)  | 对话ID     |
| 13   | local_action    | char(2)      | 收发标志   |

## 表: `addrinfo`：地址信息

| 序号 | 字段名           | 类型         | 说明                |
| ---- | ---------------- | ------------ | ------------------- |
| 0    | evidenceId       | varchar(128) | 检材ID              |
| 1    | app_type         | char(40)     | 应用类型            |
| 2    | app_name         | char(40)     | 应用名称            |
| 3    | account_id       | varchar(32)  | 账号ID              |
| 4    | account          | varchar(32)  | 账号                |
| 5    | consignee        | varchar(64)  | 收货人/收件人姓名   |
| 6    | mobile           | varchar(64)  | 联系手机号码        |
| 7    | province         | varchar(64)  | 省份                |
| 8    | city             | varchar(64)  | 城市                |
| 9    | district         | varchar(64)  | 区/县               |
| 10   | town             | varchar(64)  | 乡镇/街道           |
| 11   | sexcode          | char(1)      | 性别代码            |
| 12   | category         | char(5)      | 地址分类(如家/公司) |
| 13   | longitude        | varchar(10)  | 经度                |
| 14   | latitude         | varchar(10)  | 纬度                |
| 15   | data_type        | varchar(10)  | 数据类型            |
| 16   | postCode         | varchar(32)  | 邮政编码            |
| 17   | doorPlate        | varchar(32)  | 门牌号              |
| 18   | detailed_address | varchar(128) | 详细地址内容        |
| 19   | delete_status    | char(2)      | 删除状态            |
| 20   | delete_time      | bigint       | 删除时间            |

## 表: `browserbookmark`：浏览器信息

| 序号 | 字段名        | 类型         | 说明       |
| ---- | ------------- | ------------ | ---------- |
| 0    | evidenceId    | varchar(128) | 检材ID     |
| 1    | app_type      | char(40)     | 应用类型   |
| 2    | app_name      | char(40)     | 浏览器名称 |
| 3    | name          | varchar(128) | 书签名称   |
| 4    | url           | TEXT         | 书签URL    |
| 5    | create_time   | bigint       | 创建时间   |
| 6    | visits        | INTEGER      | 访问次数   |
| 7    | delete_status | char(2)      | 删除状态   |
| 8    | delete_time   | bigint       | 删除时间   |
| 9    | bookmark_type | char(2)      | 书签类型   |

## 表: `browsercookies`

| 序号 | 字段名        | 类型         | 说明         |
| ---- | ------------- | ------------ | ------------ |
| 0    | evidenceId    | varchar(128) | 检材ID       |
| 1    | app_type      | char(40)     | 应用类型     |
| 2    | app_name      | char(40)     | 浏览器名称   |
| 3    | key_name      | varchar(128) | Cookie键名   |
| 4    | key_value     | varchar(256) | Cookie键值   |
| 5    | url           | TEXT         | 关联域名/URL |
| 6    | create_time   | bigint       | 创建时间     |
| 7    | visits        | INTEGER      | 匹配次数     |
| 8    | delete_status | char(2)      | 删除状态     |
| 9    | delete_time   | bigint       | 删除时间     |

## 表: `browserhistory`

| 序号 | 字段名        | 类型         | 说明         |
| ---- | ------------- | ------------ | ------------ |
| 0    | evidenceId    | varchar(128) | 检材ID       |
| 1    | app_type      | char(40)     | 应用类型     |
| 2    | app_name      | char(40)     | 浏览器名称   |
| 3    | web_title     | varchar(128) | 访问网页标题 |
| 4    | url           | TEXT         | 访问网址     |
| 5    | visit_time    | bigint       | 访问时间     |
| 6    | visits        | INTEGER      | 历史访问次数 |
| 7    | delete_status | char(2)      | 删除状态     |
| 8    | delete_time   | bigint       | 删除时间     |

## 表: `calendar`

| 序号 | 字段名          | 类型         | 说明                  |
| ---- | --------------- | ------------ | --------------------- |
| 0    | evidenceId      | varchar(128) | 检材ID                |
| 1    | title           | varchar(128) | 日程标题              |
| 2    | start_time      | bigint       | 开始时间              |
| 3    | end_time        | bigint       | 结束时间              |
| 4    | event_place     | varchar(256) | 日程地点              |
| 5    | description     | TEXT         | 日程描述内容          |
| 6    | create_time     | bigint       | 创建时间              |
| 7    | latest_mod_time | bigint       | 最新修改时间          |
| 8    | delete_status   | char(2)      | 删除状态              |
| 9    | delete_time     | bigint       | 删除时间              |
| 10   | longitude       | varchar(10)  | 经度                  |
| 11   | latitude        | varchar(10)  | 纬度                  |
| 12   | above_sealevel  | varchar(10)  | 海拔                  |
| 13   | calendar_type   | varchar(255) | 日历分类(如工作/生活) |

## 表: `calllog`

| 序号 | 字段名         | 类型         | 说明                     |
| ---- | -------------- | ------------ | ------------------------ |
| 0    | evidenceId     | varchar(128) | 检材ID                   |
| 1    | calllogId      | bigint       | 通话记录ID               |
| 2    | phone          | varchar(128) | 对方电话号码             |
| 3    | type           | varchar(64)  | 呼叫类型(呼入/呼出/未接) |
| 4    | startTime      | bigint       | 通话开始时间             |
| 5    | duration       | bigint       | 通话时长(秒)             |
| 6    | deleteStatus   | char(2)      | 删除状态                 |
| 7    | isAnswered     | bit          | 是否接通                 |
| 8    | callLocation   | varchar(128) | 号码归属地/通话地点      |
| 9    | name           | varchar(64)  | 匹配通讯录姓名           |
| 10   | service        | varchar(64)  | 运营商服务               |
| 11   | involveExplain | varchar(256) | 涉案说明                 |

## 表: `channels`

| 序号 | 字段名          | 类型         | 说明               |
| ---- | --------------- | ------------ | ------------------ |
| 0    | evidenceId      | varchar(128) | 检材ID             |
| 1    | app_type        | char(40)     | 应用类型           |
| 2    | app_name        | char(40)     | 应用名称           |
| 3    | account_id      | varchar(32)  | 本机账号ID         |
| 4    | account         | varchar(64)  | 本机账号           |
| 5    | channelAccount  | varchar(64)  | 频道/公众号账号    |
| 6    | channelNickname | varchar(128) | 频道/公众号昵称    |
| 7    | channelIcon     | varchar(256) | 频道图标           |
| 8    | signature       | varchar(256) | 频道签名介绍       |
| 9    | followTime      | long         | 关注时间           |
| 10   | followJudge     | varchar(32)  | 关注状态判定       |
| 11   | channelsTitle   | varchar(256) | 频道主题           |
| 12   | likeCount       | varchar(32)  | 点赞数统计         |
| 13   | data_type       | varchar(128) | 数据分类           |
| 14   | channelMedia    | varchar(256) | 频道包含的媒体资源 |
| 15   | time            | long         | 记录时间           |

## 表: `collection`

| 序号 | 字段名      | 类型         | 说明                   |
| ---- | ----------- | ------------ | ---------------------- |
| 0    | evidenceId  | varchar(128) | 检材ID                 |
| 1    | app_type    | char(40)     | 应用类型               |
| 2    | app_name    | char(40)     | 应用名称               |
| 3    | account_id  | varchar(64)  | 归属账号ID             |
| 4    | account     | varchar(64)  | 归属账号               |
| 5    | title       | varchar(256) | 收藏项目标题           |
| 6    | from_user   | varchar(256) | 收藏来源用户           |
| 7    | type        | varchar(64)  | 收藏类型(链接/图片/等) |
| 8    | create_time | long         | 收藏时间               |

## 表: `contact`

| 序号 | 字段名         | 类型         | 说明                    |
| ---- | -------------- | ------------ | ----------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID                  |
| 1    | contactId      | varchar(64)  | 联系人ID                |
| 2    | name           | varchar(64)  | 显示姓名                |
| 3    | namePinyin     | varchar(64)  | 姓名拼音                |
| 4    | firstName      | varchar(64)  | 名字                    |
| 5    | lastName       | varchar(64)  | 姓氏                    |
| 6    | nickName       | varchar(64)  | 昵称                    |
| 7    | company        | varchar(64)  | 所在公司                |
| 8    | position       | varchar(64)  | 职位头衔                |
| 9    | phone          | varchar(512) | 电话号码列表            |
| 10   | email          | varchar(512) | 电子邮箱列表            |
| 11   | instantMessage | varchar(512) | 即时通讯账号            |
| 12   | address        | varchar(512) | 详细地址信息            |
| 13   | date           | varchar(512) | 关联日期(如生日/纪念日) |
| 14   | url            | varchar(512) | 个人主页/URL            |
| 15   | relatedName    | varchar(512) | 关联人信息              |
| 16   | socialProfile  | varchar(512) | 社交平台配置资料        |
| 17   | appellation    | varchar(64)  | 称呼/称谓               |
| 18   | note           | varchar(512) | 备注说明                |
| 19   | isFavorite     | bit          | 是否标记为收藏/特别关注 |
| 20   | myGroups       | varchar(512) | 所属通讯录分组          |
| 21   | imageUri       | varchar(512) | 联系人头像路径          |
| 22   | deleteStatus   | char (2)     | 删除状态                |
| 23   | involvePeople  | INT          | 涉案联系人标识          |

## 表: `dataFragment`

| 序号 | 字段名          | 类型         | 说明              |
| ---- | --------------- | ------------ | ----------------- |
| 0    | app_type        | char(40)     | 应用类型          |
| 1    | app_name        | char(40)     | 应用名称          |
| 2    | account         | char(64)     | 归属账号          |
| 3    | account_id      | char(64)     | 归属账号ID        |
| 4    | talker_id       | varchar(64)  | 聊天对象ID        |
| 5    | talker_account  | varchar(256) | 聊天对象账号      |
| 6    | talker_nickname | varchar(256) | 聊天对象昵称      |
| 7    | tableName       | varchar(256) | 数据所属物理表名  |
| 8    | content         | TEXT         | 碎片/残留文本内容 |
| 9    | sendtime        | bigint       | 记录时间          |
| 10   | delete_status   | char(2)      | 删除状态          |
| 11   | msgID           | INT          | 原消息ID关联      |

## 表: `emailAttachInfo`

| 序号 | 字段名         | 类型         | 说明              |
| ---- | -------------- | ------------ | ----------------- |
| 0    | evidenceId     | varchar(128) | 检材ID            |
| 1    | app_type       | char(40)     | 应用类型          |
| 2    | app_name       | char(40)     | 应用名称          |
| 3    | account        | varchar(64)  | 邮箱账号          |
| 4    | sequence_name  | INTEGER      | 附件序列号        |
| 5    | materials_name | varchar(256) | 资料名/邮件关联名 |
| 6    | file_name      | TEXT         | 附件文件名称      |
| 7    | delete_status  | char(2)      | 删除状态          |
| 8    | delete_time    | bigint       | 删除时间          |

## 表: `emailInfo`

| 序号 | 字段名            | 类型                   | 说明                        |
| ---- | ----------------- | ---------------------- | --------------------------- |
| 0    | evidenceId        | varchar(128)           | 检材ID                      |
| 1    | app_type          | char(40)               | 应用类型                    |
| 2    | app_name          | char(40)               | 应用名称                    |
| 3    | sequence_name     | integer auto_increment | 邮件序列自增ID              |
| 4    | account           | varchar(64)            | 本地邮箱账号                |
| 5    | relationship_name | varchar(64)            | 关联关系名称                |
| 6    | from_addr         | TEXT                   | 发件人邮件地址              |
| 7    | from_name         | varchar(64)            | 发件人名称                  |
| 8    | to_addr           | TEXT                   | 收件人邮件地址              |
| 9    | to_name           | varchar(64)            | 收件人名称                  |
| 10   | cc                | TEXT                   | 抄送人列表                  |
| 11   | bcc               | TEXT                   | 密送人列表                  |
| 12   | mail_send_time    | bigint                 | 邮件发送/到达时间           |
| 13   | mail_subject      | varchar(512)           | 邮件标题/主题               |
| 14   | mainfile          | TEXT                   | 邮件主文件路径              |
| 15   | mail_view_status  | char(2)                | 查阅状态(未读/已读)         |
| 16   | delete_status     | char(2)                | 删除状态                    |
| 17   | delete_time       | bigint                 | 删除时间                    |
| 18   | action_type       | char(2)                | 动作(发送/接收)             |
| 19   | content           | TEXT                   | 邮件正文内容                |
| 20   | ip_address        | bigint                 | 关联IP地址                  |
| 21   | longitude         | varchar(10)            | 经度                        |
| 22   | latitude          | varchar(10)            | 纬度                        |
| 23   | above_sealevel    | varchar(255)           | 海拔                        |
| 24   | folder_name       | varchar(255)           | 所在文件夹(收件箱/草稿箱等) |
| 25   | folder_type       | varchar(255)           | 文件夹类型                  |
| 26   | attach_status     | char(2)                | 附件状态(有/无)             |
| 27   | involveExplain    | varchar(256)           | 涉案说明                    |

## 表: `evidenceinfo`

| 序号 | 字段名          | 类型         | 说明                  |
| ---- | --------------- | ------------ | --------------------- |
| 0    | caseID          | char(32)     | 案件系统编号/案件ID   |
| 1    | evidenceId      | varchar(128) | 检材编号              |
| 2    | ownerName       | varchar(64)  | 检材持有人姓名        |
| 3    | ownerTelephone  | varchar(64)  | 持有人主要电话        |
| 4    | ownerTelephone2 | varchar(64)  | 持有人备用电话        |
| 5    | ownerCardId     | varchar(32)  | 持有人身份证号        |
| 6    | eviStorePath    | varchar(256) | 取证解析数据存储路径  |
| 7    | analysedApps    | TEXT         | 本检材已解析的App列表 |
| 8    | analyseTime     | bigint       | 解析分析时间          |
| 9    | isanalysis      | char(2)      | 是否解析完毕状态      |

## 表: `file`

| 序号 | 字段名        | 类型         | 说明              |
| ---- | ------------- | ------------ | ----------------- |
| 0    | evidenceId    | varchar(128) | 检材ID            |
| 1    | fileId        | varchar(128) | 物理文件唯一ID    |
| 2    | data_type     | INT          | 文件数据分类      |
| 3    | file_name     | varchar(32)  | 文件名称          |
| 4    | file_type     | char(32)     | 文件扩展名/类型   |
| 5    | size          | char(32)     | 文件大小(字节)    |
| 6    | file_path     | varchar(128) | 存储绝对路径      |
| 7    | create_date   | char(32)     | 文件创建日期      |
| 8    | modify_date   | char(32)     | 文件修改日期      |
| 9    | lastopen_date | char(32)     | 最后访问/打开日期 |
| 10   | delete_status | char(2)      | 文件删除状态      |

## 表: `groupmember`

| 序号 | 字段名               | 类型         | 说明                     |
| ---- | -------------------- | ------------ | ------------------------ |
| 0    | evidenceId           | varchar(128) | 检材ID                   |
| 1    | app_type             | char(40)     | 应用类型                 |
| 2    | app_name             | char(40)     | 应用名称                 |
| 3    | account_id           | varchar(64)  | 归属账号ID               |
| 4    | account              | varchar(64)  | 归属账号                 |
| 5    | session_type         | char(40)     | 会话类型                 |
| 6    | group_num            | varchar(128) | 群号/群ID                |
| 7    | group_name           | varchar(128) | 群名称                   |
| 8    | friend_id            | varchar(64)  | 成员用户ID               |
| 9    | friend_account       | varchar(64)  | 成员账号                 |
| 10   | im_friend_nickname   | varchar(256) | 成员在群内的昵称(群名片) |
| 11   | friend_group         | varchar(128) | 成员所属分组             |
| 12   | friend_remark        | varchar(64)  | 本机对该成员的备注       |
| 13   | area                 | char(3)      | 地区                     |
| 14   | city_code            | char(6)      | 城市代码                 |
| 15   | fixed_phone          | varchar(32)  | 固定电话                 |
| 16   | msisdn               | varchar(32)  | 成员手机号               |
| 17   | email_account        | varchar(64)  | 成员电子邮箱             |
| 18   | certificate_type     | char(3)      | 证件类型                 |
| 19   | certificate_code     | char(128)    | 证件号码                 |
| 20   | sexcode              | char(1)      | 性别                     |
| 21   | age                  | INTEGER      | 年龄                     |
| 22   | postal_address       | varchar(256) | 地址                     |
| 23   | postal_code          | char(6)      | 邮编                     |
| 24   | occupation_name      | varchar(128) | 职业                     |
| 25   | blood_type           | char(1)      | 血型                     |
| 26   | name                 | varchar(64)  | 真实姓名                 |
| 27   | sign_name            | TEXT         | 签名                     |
| 28   | personal_desc        | TEXT         | 简介                     |
| 29   | reg_city             | varchar(256) | 注册城市                 |
| 30   | graduateschool       | varchar(256) | 毕业学校                 |
| 31   | zodiac               | varchar(64)  | 生肖                     |
| 32   | constelletion        | varchar(64)  | 星座                     |
| 33   | birthday             | char(32)     | 生日                     |
| 34   | province             | varchar(12)  | 省份                     |
| 35   | establish_time       | bigint       | 账号创建时间             |
| 36   | join_time            | bigint       | 加入群组时间             |
| 37   | height               | varchar(32)  | 身高                     |
| 38   | country              | varchar(32)  | 国家                     |
| 39   | education_background | varchar(32)  | 学历                     |
| 40   | avatar               | varchar(255) | 头像链接/路径            |
| 41   | delete_status        | char(2)      | 删除状态                 |
| 42   | delete_time          | bigint       | 删除时间                 |

## 表: `healthAchievements`

| 序号 | 字段名         | 类型         | 说明                 |
| ---- | -------------- | ------------ | -------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID               |
| 1    | created_time   | char(32)     | 记录创建时间         |
| 2    | earned_date    | char(32)     | 获得成就日期         |
| 3    | achievement    | char(128)    | 获得成就名称         |
| 4    | value          | char(32)     | 成就分值/数值        |
| 5    | unit           | char(32)     | 数值单位             |
| 6    | creator_device | INT          | 产生该成就的设备标识 |

## 表: `health_HeadphoneAudio`

| 序号 | 字段名              | 类型         | 说明           |
| ---- | ------------------- | ------------ | -------------- |
| 0    | evidenceId          | varchar(128) | 检材ID         |
| 1    | data_id             | char(32)     | 数据条目ID     |
| 2    | start_time          | char(32)     | 监测开始时间   |
| 3    | end_time            | char(32)     | 监测结束时间   |
| 4    | decibels            | varchar(128) | 音量分贝值     |
| 5    | bundle_name         | char(32)     | 发声应用包名   |
| 6    | device_name         | char(32)     | 耳机设备名称   |
| 7    | device_manufacturer | char(32)     | 耳机设备制造商 |
| 8    | device_model        | char(32)     | 耳机设备型号   |
| 9    | local_identifier    | char(32)     | 本地硬件标识符 |
| 10   | key                 | char(32)     | 键值标识       |

## 表: `health_HeartRate`：心率信息

| 序号 | 字段名              | 类型         | 说明               |
| ---- | ------------------- | ------------ | ------------------ |
| 0    | evidenceId          | varchar(128) | 检材ID             |
| 1    | start_time          | char(32)     | 测量开始时间       |
| 2    | end_time            | char(32)     | 测量结束时间       |
| 3    | heart_rate          | char(32)     | 心率值(BPM)        |
| 4    | heart_rate_context  | char(32)     | 心率测量上下文环境 |
| 5    | add_time            | char(32)     | 数据写入时间       |
| 6    | device_name         | char(32)     | 测量设备名称       |
| 7    | device_manufacturer | char(32)     | 测量设备制造商     |
| 8    | hardware            | char(32)     | 硬件信息           |
| 9    | source              | char(32)     | 数据来源           |
| 10   | software_version    | char(32)     | 软件系统版本       |
| 11   | timezone            | char(32)     | 测量所在时区       |

## 表: `health_Provenances`：

| 序号 | 字段名              | 类型         | 说明                   |
| ---- | ------------------- | ------------ | ---------------------- |
| 0    | evidenceId          | varchar(128) | 检材ID                 |
| 1    | origin_product_type | char(32)     | 原始数据产生设备类型   |
| 2    | origin_os_build     | char(32)     | 原始设备系统编译版本   |
| 3    | local_product_type  | char(32)     | 存储数据的本地设备类型 |
| 4    | local_os_build      | char(32)     | 本地系统编译版本       |
| 5    | source_id           | char(32)     | 数据来源ID             |
| 6    | source_name         | char(32)     | 数据来源应用/设备名    |
| 7    | source_version      | char(32)     | 来源版本               |
| 8    | device_id           | char(32)     | 关联设备唯一ID         |
| 9    | device              | char(32)     | 设备名称描述           |
| 10   | timezone            | char(32)     | 来源时区               |

## 表: `health_RestingHeartRate`：

| 序号 | 字段名             | 类型         | 说明            |
| ---- | ------------------ | ------------ | --------------- |
| 0    | evidenceId         | varchar(128) | 检材ID          |
| 1    | start_time         | char(32)     | 监测开始时间    |
| 2    | end_time           | char(32)     | 监测结束时间    |
| 3    | resting_heart_rate | char(32)     | 静息心率值(BPM) |
| 4    | add_time           | char(32)     | 添加记录时间    |
| 5    | hardware           | char(32)     | 测量硬件信息    |
| 6    | source             | char(32)     | 数据来源        |

## 表: `health_Steps`：步数信息

| 序号 | 字段名     | 类型         | 说明         |
| ---- | ---------- | ------------ | ------------ |
| 0    | evidenceId | varchar(128) | 检材ID       |
| 1    | start_time | char(32)     | 开始计步时间 |
| 2    | end_time   | char(32)     | 结束计步时间 |
| 3    | steps      | char(32)     | 步数         |
| 4    | duration   | varchar(128) | 持续时长     |
| 5    | device     | char(32)     | 记录设备信息 |

## 表: `health_UserEnteredData`：用户健康信息

| 序号 | 字段名           | 类型         | 说明       |
| ---- | ---------------- | ------------ | ---------- |
| 0    | evidenceId       | varchar(128) | 检材ID     |
| 1    | time             | char(32)     | 录入时间   |
| 2    | weight_kilograms | char(32)     | 体重(千克) |
| 3    | weight_stone     | char(32)     | 体重(英石) |
| 4    | weight_pounds    | char(32)     | 体重(磅)   |

## 表: `health_Workouts`：锻炼信息

| 序号 | 字段名               | 类型         | 说明                       |
| ---- | -------------------- | ------------ | -------------------------- |
| 0    | evidenceId           | varchar(128) | 检材ID                     |
| 1    | start_time           | char(32)     | 运动开始时间               |
| 2    | end_time             | char(32)     | 运动结束时间               |
| 3    | type                 | char(32)     | 运动类型(跑步/骑行/游泳等) |
| 4    | total_time_duration  | char(32)     | 运动总耗时                 |
| 5    | duration             | varchar(128) | 持续时长格式化呈现         |
| 6    | distance_km          | char(32)     | 距离(公里)                 |
| 7    | distance_miles       | char(32)     | 距离(英里)                 |
| 8    | goal_type            | char(32)     | 运动目标类型               |
| 9    | goal                 | char(32)     | 运动目标数值               |
| 10   | total_active_energy  | char(32)     | 消耗活动能量/卡路里        |
| 11   | total_resting_energy | char(32)     | 消耗静息能量               |
| 12   | average_METs         | char(32)     | 平均代谢当量(METs)         |
| 13   | min_heart_rate       | char(32)     | 最低心率                   |
| 14   | max_heart_rate       | char(32)     | 最高心率                   |
| 15   | average_heart_rate   | char(32)     | 平均心率                   |
| 16   | temperature_c        | char(32)     | 环境温度(摄氏度)           |
| 17   | temperature_f        | char(32)     | 环境温度(华氏度)           |
| 18   | humidity             | char(32)     | 环境湿度                   |
| 19   | latitude             | char(32)     | 运动位置纬度               |
| 20   | longitude            | char(32)     | 运动位置经度               |
| 21   | min_ground_elevation | char(32)     | 最低海拔                   |
| 22   | max_ground_elevation | char(32)     | 最高海拔                   |
| 23   | hardware             | char(32)     | 硬件信息                   |
| 24   | source               | char(32)     | 来源应用/设备              |
| 25   | software_version     | char(32)     | 软件版本                   |
| 26   | timezone             | char(32)     | 运动时区                   |
| 27   | add_time             | char(32)     | 数据写入时间               |

## 表: `historyRecordInfo`：历史记录信息

| 序号 | 字段名        | 类型         | 说明                 |
| ---- | ------------- | ------------ | -------------------- |
| 0    | evidenceId    | varchar(128) | 检材ID               |
| 1    | app_type      | char(40)     | 应用类型             |
| 2    | app_name      | char(40)     | 应用名称             |
| 3    | account_id    | varchar(32)  | 账号ID               |
| 4    | account       | varchar(64)  | 账号                 |
| 5    | record_id     | varchar(64)  | 记录唯一ID           |
| 6    | content       | TEXT         | 历史记录详细内容     |
| 7    | user_name     | varchar(64)  | 产生记录的用户名称   |
| 8    | user_id       | varchar(64)  | 产生记录的用户ID     |
| 9    | type          | INT          | 历史记录操作类型分类 |
| 10   | create_time   | bigint       | 记录产生时间         |
| 11   | delete_status | char(2)      | 删除状态             |
| 12   | delete_time   | bigint       | 删除时间             |

## 表: `keychain`

| 序号 | 字段名           | 类型         | 说明                     |
| ---- | ---------------- | ------------ | ------------------------ |
| 0    | evidenceId       | varchar(128) | 检材ID                   |
| 1    | type             | INT          | Keychain记录类型         |
| 2    | service          | char(64)     | 服务名称                 |
| 3    | port             | char(16)     | 关联端口                 |
| 4    | account          | char(128)    | 保存的账号/凭证用户名    |
| 5    | create_date      | char(32)     | 凭证创建日期             |
| 6    | modify_date      | char(32)     | 凭证修改日期             |
| 7    | data             | BLOB         | 加密数据内容(通常为密码) |
| 8    | access_group     | char(32)     | 访问权限组               |
| 9    | protection_class | char(32)     | 存储保护等级             |

## 表: `merchinfo`

| 序号 | 字段名           | 类型          | 说明                      |
| ---- | ---------------- | ------------- | ------------------------- |
| 0    | evidenceId       | varchar(128)  | 检材ID                    |
| 1    | app_type         | char(40)      | 应用类型(通常为电商/购物) |
| 2    | app_name         | char(40)      | 应用名称                  |
| 3    | account_id       | varchar(32)   | 本机账号ID                |
| 4    | account          | varchar(64)   | 本机账号                  |
| 5    | search_word      | char(128)     | 搜索该商品的关键词        |
| 6    | materials_source | varchar(64)   | 商品/素材来源平台         |
| 7    | os_product_id    | char(128)     | 系统级商品编号ID          |
| 8    | materials_name   | char(128)     | 商品名称/标题             |
| 9    | create_time      | bigint        | 商品查看/记录创建时间     |
| 10   | money            | decimal(10,2) | 商品标价/金额             |
| 11   | url              | TEXT          | 商品详情页链接            |
| 12   | sellerID         | varchar(64)   | 所属卖家ID/店铺ID         |
| 13   | extract_desc     | TEXT          | 提取的关键描述内容        |
| 14   | buycount         | INTEGER       | 购买/意向数量             |
| 15   | delete_status    | char(2)       | 删除状态                  |
| 16   | delete_time      | bigint        | 删除时间                  |

## 表: `merchmsg`：与商家对话信息

| 序号 | 字段名         | 类型         | 说明                       |
| ---- | -------------- | ------------ | -------------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID                     |
| 1    | app_type       | char(40)     | 应用类型                   |
| 2    | app_name       | char(40)     | 应用名称                   |
| 3    | account        | varchar(64)  | 归属账号                   |
| 4    | account_id     | varchar(64)  | 归属账号ID                 |
| 5    | content        | TEXT         | 与卖家沟通的正文内容       |
| 6    | sellerID       | varchar(32)  | 卖家ID/客服ID              |
| 7    | sender         | varchar(64)  | 消息发送方标识             |
| 8    | ProductImages  | varchar(128) | 会话涉及的商品图片         |
| 9    | role_type      | char(10)     | 发送人角色(买家/卖家/客服) |
| 10   | extension      | varchar(512) | 扩展交易信息/卡片信息      |
| 11   | regis_nickname | varchar(64)  | 注册昵称                   |
| 12   | talker_name    | varchar(64)  | 聊天对象名称               |
| 13   | talker_id      | varchar(64)  | 聊天对象ID                 |
| 14   | local_action   | varchar(64)  | 本地操作标志(收/发)        |
| 15   | content_type   | varchar(64)  | 内容类型                   |
| 16   | sendtime       | bigint       | 消息收发时间               |

## 表: `miniprograms`：小程序信息

| 序号 | 字段名          | 类型         | 说明                   |
| ---- | --------------- | ------------ | ---------------------- |
| 0    | evidenceId      | varchar(128) | 检材ID                 |
| 1    | account_id      | varchar(32)  | 使用该小程序的主账号ID |
| 2    | account         | varchar(64)  | 使用该小程序的主账号   |
| 3    | app_type        | char(40)     | 宿主应用类型(如微信)   |
| 4    | app_name        | char(40)     | 宿主应用名称           |
| 5    | program_id      | varchar(64)  | 小程序唯一ID(AppID)    |
| 6    | program_account | varchar(64)  | 小程序后台原始账号     |
| 7    | program_name    | varchar(256) | 小程序公开名称         |
| 8    | icon            | varchar(256) | 小程序图标路径         |
| 9    | version         | varchar(64)  | 使用的小程序版本       |
| 10   | type            | varchar(64)  | 小程序分类             |
| 11   | company         | varchar(64)  | 开发公司/开发者主体    |
| 12   | last_use_time   | long         | 最后一次打开使用时间   |

## 表: `navInfo`：导航信息

| 序号 | 字段名                     | 类型         | 说明                   |
| ---- | -------------------------- | ------------ | ---------------------- |
| 0    | EvidenceId                 | varchar(128) | 检材ID                 |
| 1    | app_type                   | char(20)     | 应用类型               |
| 2    | app_name                   | char(40)     | 应用名称(地图/出行App) |
| 3    | account_id                 | varchar(32)  | 账号ID                 |
| 4    | account                    | varchar(64)  | 账号                   |
| 5    | start_time                 | bigint       | 出发时间/起飞时间      |
| 6    | depart                     | varchar(64)  | 出发地名称             |
| 7    | depart_address             | varchar(128) | 出发地详细地址         |
| 8    | start_longitude            | varchar(10)  | 出发地经度             |
| 9    | start_latitude             | varchar(10)  | 出发地纬度             |
| 10   | start_above_sealevel       | varchar(10)  | 出发地海拔             |
| 11   | end_time                   | bigint       | 到达时间/规划降落时间  |
| 12   | destination                | varchar(64)  | 目的地名称             |
| 13   | destination_address        | varchar(128) | 目的地详细地址         |
| 14   | destination_longitude      | varchar(10)  | 目的地经度             |
| 15   | destination_latitude       | varchar(10)  | 目的地纬度             |
| 16   | destination_above_sealevel | varchar(10)  | 目的地海拔             |
| 17   | flightid                   | varchar(20)  | 航班号/火车车次号      |
| 18   | purchase_price             | bigint       | 购票/打车价格          |
| 19   | aircom                     | varchar(128) | 航空公司/铁路局        |
| 20   | order_num                  | varchar(128) | 关联出行订单号         |
| 21   | ticket_status              | char(2)      | 票务状态/行程状态      |
| 22   | order_time                 | bigint       | 下单购票时间           |
| 23   | latest_mod_time            | bigint       | 订单最后修改时间       |
| 24   | delete_status              | char(2)      | 删除状态               |
| 25   | delete_time                | bigint       | 删除时间               |
| 26   | car_company                | varchar(256) | 网约车服务商平台       |
| 27   | pay_info                   | varchar(256) | 支付手段详情           |
| 28   | voice_path                 | varchar(256) | 导航语音记录文件路径   |
| 29   | car_number                 | varchar(64)  | 服务车辆车牌号         |
| 30   | driver_name                | varchar(64)  | 司机姓名               |
| 31   | msisdn                     | varchar(32)  | 司机联系电话           |
| 32   | involveNavigate            | INT          | 涉案导航/逃跑路线标识  |

## 表: `note`：备忘录信息

| 序号 | 字段名            | 类型         | 说明                      |
| ---- | ----------------- | ------------ | ------------------------- |
| 0    | evidenceId        | varchar(128) | 检材ID                    |
| 1    | create_date       | char(32)     | 备忘录创建时间            |
| 2    | modification_date | char(32)     | 备忘录修改时间            |
| 3    | lastopen_date     | char(32)     | 最后打开查看时间          |
| 4    | encrypted         | INT          | 是否启用应用锁/加密       |
| 5    | password_hit      | char(32)     | 密码提示信息              |
| 6    | title             | char(32)     | 备忘录标题                |
| 7    | folder_name       | char(32)     | 所属文件夹名称            |
| 8    | noteId            | char(32)     | 笔记记录全局ID            |
| 9    | content           | char(32)     | 备忘录正文内容            |
| 10   | typeUti           | char(32)     | 文档类型UTI(统一类型标识) |
| 11   | media_filepath    | char(32)     | 备忘录内嵌媒体文件路径    |

## 表: `orderinfo`：订单信息

| 序号 | 字段名             | 类型         | 说明                           |
| ---- | ------------------ | ------------ | ------------------------------ |
| 0    | evidenceId         | varchar(128) | 检材ID                         |
| 1    | app_type           | char(40)     | 应用类型(外卖/电商)            |
| 2    | app_name           | char(40)     | 应用名称                       |
| 3    | account            | varchar(64)  | 购买账号                       |
| 4    | order_number       | varchar(64)  | 系统订单号                     |
| 5    | order_time         | char(128)    | 用户下单时间                   |
| 6    | os_product_id      | char(128)    | 购买的商品ID                   |
| 7    | materials_name     | char(128)    | 商品名称摘要                   |
| 8    | materials_property | char(128)    | 商品属性(尺码/颜色/配置等)     |
| 9    | price              | long         | 商品单价                       |
| 10   | payment_amount     | varchar(64)  | 实际支付总金额                 |
| 11   | order_status       | varchar(64)  | 订单当前状态(待发货/已签收等)  |
| 12   | seller             | varchar(64)  | 卖家/商户名称                  |
| 13   | sellerID           | varchar(64)  | 卖家/商户系统ID                |
| 14   | buycount           | INTEGER      | 购买商品数量                   |
| 15   | placeOrderCount    | INT          | 该用户累计下单次数             |
| 16   | placeOrderName     | varchar(64)  | 下单人记录姓名                 |
| 17   | tailNumber         | int(64)      | 支付使用的银行卡尾号           |
| 18   | address_Id         | varchar(64)  | 收货地址关联ID                 |
| 19   | delete_status      | char(2)      | 删除状态                       |
| 20   | paymentMethods     | varchar(64)  | 支付途径(微信/支付宝/信用卡等) |
| 21   | paymentType        | varchar(64)  | 支付类型标签                   |
| 22   | recipient          | varchar(64)  | 订单收件人真实姓名             |
| 23   | remark             | varchar(128) | 订单备注/留言                  |
| 24   | useCondition       | varchar(128) | 卡券使用限制条件               |
| 25   | effectiveDate      | varchar(64)  | 卡券生效日期                   |
| 26   | withdrawalsBank    | varchar(64)  | 退款/提现去向银行              |
| 27   | withdrawalTime     | varchar(64)  | 提现发起时间                   |
| 28   | arrivalTime        | varchar(64)  | 提现到账时间                   |
| 29   | summary            | varchar(128) | 交易摘要说明                   |
| 30   | delete_time        | bigint       | 订单删除时间                   |

## 表: `positionInfo`：位置信息

| 序号 | 字段名          | 类型         | 说明                        |
| ---- | --------------- | ------------ | --------------------------- |
| 0    | evidenceId      | varchar(128) | 检材ID                      |
| 1    | app_type        | char(20)     | 应用类型                    |
| 2    | app_name        | char(40)     | 采集定位的应用名            |
| 3    | account_id      | varchar(32)  | 账号ID                      |
| 4    | account         | varchar(64)  | 账号                        |
| 5    | locate_type     | char(2)      | 定位技术手段(GPS/基站/WIFI) |
| 6    | login_time      | bigint       | 定位获取/上报时间           |
| 7    | city_code       | varchar(256) | 解析的城市代码              |
| 8    | company_address | varchar(512) | 逆向解析的街道/公司地址     |
| 9    | longitude       | varchar(32)  | 经度                        |
| 10   | latitude        | varchar(32)  | 纬度                        |
| 11   | above_sealevel  | varchar(10)  | 海拔高度                    |
| 12   | delete_status   | char(2)      | 删除状态                    |
| 13   | delete_time     | bigint       | 删除时间                    |
| 14   | involveAddress  | INT          | 是否属于涉案关键地址        |

## 表: `searchinfo`：搜索信息

| 序号 | 字段名        | 类型         | 说明                  |
| ---- | ------------- | ------------ | --------------------- |
| 0    | evidenceId    | varchar(128) | 检材ID                |
| 1    | app_type      | char(40)     | 应用类型              |
| 2    | app_name      | char(40)     | 发生搜索的应用名      |
| 3    | account       | varchar(64)  | 用户账号              |
| 4    | search_word   | char(128)    | 搜索输入的关键词/句子 |
| 5    | create_time   | bigint       | 进行搜索的时间        |
| 6    | longitude     | varchar(32)  | 搜索时所处经度        |
| 7    | latitude      | varchar(32)  | 搜索时所处纬度        |
| 8    | delete_status | char(2)      | 删除状态              |
| 9    | delete_time   | bigint       | 删除时间              |

## 表: `sms`:短信信息

| 序号 | 字段名         | 类型         | 说明            |
| ---- | -------------- | ------------ | --------------- |
| 0    | evidenceId     | varchar(128) | 检材ID          |
| 1    | smsId          | varchar(64)  | 短信系统记录ID  |
| 2    | type           | varchar(64)  | 类别(发送/接收) |
| 3    | phone          | varchar(128) | 对方通信号码    |
| 4    | sendTime       | bigint       | 发送时间        |
| 5    | receiveTime    | bigint       | 接收/入库时间   |
| 6    | body           | varchar(512) | 短信正文内容    |
| 7    | deleteStatus   | char(2)      | 删除状态        |
| 8    | isRead         | bit          | 是否已被阅读    |
| 9    | involveExplain | varchar(256) | 涉案分析说明    |

## 表: `statisticdocinfo` (统计-个人文档传输)

| 序号 | 字段名         | 类型         | 说明                |
| ---- | -------------- | ------------ | ------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID              |
| 1    | app_type       | char(40)     | 应用类型            |
| 2    | app_name       | char(40)     | 应用名称            |
| 3    | account        | char(64)     | 本机账号            |
| 4    | account_id     | char(64)     | 本机账号ID          |
| 5    | friend_id      | varchar(64)  | 收发好友ID          |
| 6    | friend_account | varchar(256) | 收发好友账号        |
| 7    | title          | varchar(256) | 传输文档标题/文件名 |
| 8    | sendtime       | bigint       | 传输时间            |
| 9    | source         | varchar(256) | 文件来源            |
| 10   | filePath       | varchar(256) | 检材中文件保存路径  |
| 11   | involveExplain | varchar(256) | 涉案说明            |

## 表: `statisticgroupdocinfo` (统计-群组文档传输)

| 序号 | 字段名         | 类型         | 说明            |
| ---- | -------------- | ------------ | --------------- |
| 0    | evidenceId     | varchar(128) | 检材ID          |
| 1    | app_type       | char(40)     | 应用类型        |
| 2    | app_name       | char(40)     | 应用名称        |
| 3    | account        | char(64)     | 本机账号        |
| 4    | group_num      | varchar(256) | 文档所在群组号  |
| 5    | sender_id      | varchar(64)  | 发送者ID        |
| 6    | sender_account | varchar(256) | 发送者账号      |
| 7    | title          | varchar(256) | 文档标题/文件名 |
| 8    | sendtime       | bigint       | 传输时间        |
| 9    | source         | varchar(256) | 文件来源        |
| 10   | filePath       | varchar(256) | 保存路径        |
| 11   | involveExplain | varchar(256) | 涉案说明        |

## 表: `statisticgrouplocationinfo` (统计-群组位置共享)

| 序号 | 字段名         | 类型         | 说明                 |
| ---- | -------------- | ------------ | -------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID               |
| 1    | app_type       | char(40)     | 应用类型             |
| 2    | app_name       | char(40)     | 应用名称             |
| 3    | account        | char(64)     | 本机账号             |
| 4    | group_num      | varchar(256) | 发生位置共享的群号   |
| 5    | sender_id      | varchar(64)  | 位置发送者ID         |
| 6    | sender_account | varchar(256) | 位置发送者账号       |
| 7    | sendtime       | bigint       | 分享/发送时间        |
| 8    | poiname        | varchar(256) | 位置POI兴趣点名称    |
| 9    | label          | varchar(256) | 位置具体文本标签描述 |
| 10   | x_axis         | varchar(10)  | X轴(经度)            |
| 11   | y_axis         | varchar(10)  | Y轴(纬度)            |
| 12   | involveExplain | varchar(256) | 涉案说明             |

## 表: `statisticgroupmsginfo` (统计-群组消息汇总)

| 序号 | 字段名            | 类型         | 说明                     |
| ---- | ----------------- | ------------ | ------------------------ |
| 0    | evidenceId        | varchar(128) | 检材ID                   |
| 1    | app_type          | char(40)     | 应用类型                 |
| 2    | app_name          | char(40)     | 应用名称                 |
| 3    | account           | char(64)     | 本机账号                 |
| 4    | account_id        | char(64)     | 本机账号ID               |
| 5    | group_num         | varchar(256) | 群组号码                 |
| 6    | group_name        | varchar(256) | 群组名称                 |
| 7    | group_remarkName  | varchar(256) | 群组备注名               |
| 8    | member_num        | INTEGER      | 群组人数                 |
| 9    | time_begin        | bigint       | 首次消息时间             |
| 10   | time_latest       | bigint       | 最后消息时间             |
| 11   | msgCount          | INTEGER      | 总消息条数               |
| 12   | payCount          | INTEGER      | 包含的支付记录条数       |
| 13   | docCount          | INTEGER      | 包含的文档记录条数       |
| 14   | locationCount     | INTEGER      | 包含的位置分享条数       |
| 15   | voiceCount        | INTEGER      | 包含的语音条数           |
| 16   | voipCount         | INTEGER      | 包含的音视频通话记录条数 |
| 17   | notificationCount | INTEGER      | 包含的系统通知条数       |
| 18   | involveExplain    | varchar(256) | 涉案说明                 |

## 表: `statisticgroupnotificationinfo` (统计-群组系统通知)

| 序号 | 字段名         | 类型         | 说明                         |
| ---- | -------------- | ------------ | ---------------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID                       |
| 1    | app_type       | char(40)     | 应用类型                     |
| 2    | app_name       | char(40)     | 应用名称                     |
| 3    | account        | char(64)     | 本机账号                     |
| 4    | group_num      | varchar(256) | 群组号码                     |
| 5    | content        | TEXT         | 系统通知正文(如XX加入了群聊) |
| 6    | sender_id      | varchar(64)  | 触发通知的用户ID             |
| 7    | sender_account | varchar(256) | 触发通知的用户账号           |
| 8    | sendtime       | bigint       | 通知下发时间                 |
| 9    | involveExplain | varchar(256) | 涉案关联说明                 |

## 表: `statisticgrouppayinfo` (统计-群组支付/红包)

| 序号 | 字段名           | 类型         | 说明                  |
| ---- | ---------------- | ------------ | --------------------- |
| 0    | evidenceId       | varchar(128) | 检材ID                |
| 1    | app_type         | char(40)     | 应用类型              |
| 2    | app_name         | char(40)     | 应用名称              |
| 3    | account          | char(64)     | 本机账号              |
| 4    | group_num        | varchar(256) | 支付产生的群组号      |
| 5    | receiver_id      | varchar(64)  | 收款方ID              |
| 6    | receiver_account | varchar(256) | 收款方账号            |
| 7    | sender_id        | varchar(64)  | 付款方ID              |
| 8    | sender_account   | varchar(256) | 付款方账号            |
| 9    | amount           | varchar(16)  | 交易金额              |
| 10   | paytype          | char(2)      | 交易类型(转账/群红包) |
| 11   | sendtime         | bigint       | 交易发生时间          |
| 12   | pay_memo         | varchar(256) | 支付留言/红包封面留言 |
| 13   | involveExplain   | varchar(256) | 涉案洗钱/赌博分析说明 |

## 表: `statisticgroupvoiceinfo` (统计-群组语音消息)

| 序号 | 字段名         | 类型         | 说明                 |
| ---- | -------------- | ------------ | -------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID               |
| 1    | app_type       | char(40)     | 应用类型             |
| 2    | app_name       | char(40)     | 应用名称             |
| 3    | account        | char(64)     | 本机账号             |
| 4    | group_num      | varchar(256) | 群组号码             |
| 5    | sender_id      | varchar(64)  | 语音发送者ID         |
| 6    | sender_account | varchar(256) | 语音发送者账号       |
| 7    | sendtime       | bigint       | 发送时间             |
| 8    | length         | INT          | 语音消息时长(秒)     |
| 9    | mes_local_id   | varchar(256) | 关联本地消息ID       |
| 10   | filePath       | varchar(256) | 音频文件本地存储路径 |
| 11   | involveExplain | varchar(256) | 涉案说明             |

## 表: `statisticgroupvoipinfo` (统计-群组语音/视频通话)

| 序号 | 字段名         | 类型         | 说明                 |
| ---- | -------------- | ------------ | -------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID               |
| 1    | app_type       | char(40)     | 应用类型             |
| 2    | app_name       | char(40)     | 应用名称             |
| 3    | account        | char(64)     | 本机账号             |
| 4    | group_num      | varchar(256) | 群组号码             |
| 5    | sender_id      | varchar(64)  | 呼叫发起者ID         |
| 6    | sender_account | varchar(256) | 呼叫发起者账号       |
| 7    | sendtime       | bigint       | 呼叫发生时间         |
| 8    | duration       | varchar(16)  | 通话成功建立后的时长 |
| 9    | involveExplain | varchar(256) | 涉案说明             |

## 表: `statisticlocationinfo` (统计-个人位置共享)

| 序号 | 字段名         | 类型         | 说明          |
| ---- | -------------- | ------------ | ------------- |
| 0    | evidenceId     | varchar(128) | 检材ID        |
| 1    | app_type       | char(40)     | 应用类型      |
| 2    | app_name       | char(40)     | 应用名称      |
| 3    | account        | char(64)     | 本机账号      |
| 4    | account_id     | char(64)     | 本机账号ID    |
| 5    | friend_id      | varchar(64)  | 对端好友ID    |
| 6    | friend_account | varchar(256) | 对端好友账号  |
| 7    | sendtime       | bigint       | 分享发送时间  |
| 8    | poiname        | varchar(256) | POI兴趣点名称 |
| 9    | label          | varchar(256) | 地址文本标签  |
| 10   | x_axis         | varchar(10)  | X轴经度       |
| 11   | y_axis         | varchar(10)  | Y轴纬度       |
| 12   | involveExplain | varchar(256) | 涉案说明      |

## 表: `statisticmsginfo` (统计-私聊消息汇总)

| 序号 | 字段名            | 类型         | 说明               |
| ---- | ----------------- | ------------ | ------------------ |
| 0    | evidenceId        | varchar(128) | 检材ID             |
| 1    | app_type          | char(40)     | 应用类型           |
| 2    | app_name          | char(40)     | 应用名称           |
| 3    | account           | char(64)     | 本机账号           |
| 4    | account_id        | char(64)     | 本机账号ID         |
| 5    | friend_id         | varchar(64)  | 对方好友ID         |
| 6    | friend_account    | varchar(256) | 对方好友账号       |
| 7    | friend_nickname   | varchar(256) | 对方昵称           |
| 8    | friend_remarkname | varchar(256) | 对方备注名         |
| 9    | time_begin        | bigint       | 会话首次消息时间   |
| 10   | time_latest       | bigint       | 会话最后消息时间   |
| 11   | msgCount          | INTEGER      | 消息总数           |
| 12   | msgTextEmojiCount | INTEGER      | 文本与表情消息总数 |
| 13   | payCount          | INTEGER      | 支付交互记录数     |
| 14   | docCount          | INTEGER      | 文件传输交互数     |
| 15   | locationCount     | INTEGER      | 位置分享条数       |
| 16   | voiceCount        | INTEGER      | 语音消息条数       |
| 17   | voipCount         | INTEGER      | 实时音视频通话次数 |
| 18   | involveExplain    | varchar(256) | 涉案重点人分析说明 |

## 表: `statisticpayinfo` (统计-个人支付/转账)

| 序号 | 字段名         | 类型         | 说明                       |
| ---- | -------------- | ------------ | -------------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID                     |
| 1    | app_type       | char(40)     | 应用类型                   |
| 2    | app_name       | char(40)     | 应用名称                   |
| 3    | account        | char(64)     | 本机账号                   |
| 4    | account_id     | char(64)     | 本机账号ID                 |
| 5    | friend_id      | varchar(64)  | 交易对象ID                 |
| 6    | friend_account | varchar(256) | 交易对象账号               |
| 7    | amount         | varchar(16)  | 交易金额                   |
| 8    | paytype        | char(2)      | 交易类型(扫码/转账/红包等) |
| 9    | flows          | char(2)      | 资金流水方向(进账/出账)    |
| 10   | sendtime       | bigint       | 交易发生时间               |
| 11   | pay_memo       | varchar(256) | 支付附加留言摘要           |
| 12   | involveExplain | varchar(256) | 涉案资金往来分析           |

## 表: `statisticvoiceinfo` (统计-个人语音消息)

| 序号 | 字段名         | 类型         | 说明                 |
| ---- | -------------- | ------------ | -------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID               |
| 1    | app_type       | char(40)     | 应用类型             |
| 2    | app_name       | char(40)     | 应用名称             |
| 3    | account        | char(64)     | 本机账号             |
| 4    | account_id     | char(64)     | 本机账号ID           |
| 5    | friend_id      | varchar(64)  | 对端聊天对象ID       |
| 6    | friend_account | varchar(256) | 对端聊天对象账号     |
| 7    | sendtime       | bigint       | 发送时间             |
| 8    | length         | INT          | 音频时长(秒)         |
| 9    | mes_local_id   | varchar(256) | 本地关联消息ID       |
| 10   | filePath       | varchar(256) | 本地提取音频文件路径 |
| 11   | involveExplain | varchar(256) | 涉案说明             |

## 表: `statisticvoipinfo` (统计-个人音视频通话)

| 序号 | 字段名         | 类型         | 说明             |
| ---- | -------------- | ------------ | ---------------- |
| 0    | evidenceId     | varchar(128) | 检材ID           |
| 1    | app_type       | char(40)     | 应用类型         |
| 2    | app_name       | char(40)     | 应用名称         |
| 3    | account        | char(64)     | 本机账号         |
| 4    | account_id     | char(64)     | 本机账号ID       |
| 5    | friend_id      | varchar(64)  | 通话对象ID       |
| 6    | friend_account | varchar(256) | 通话对象账号     |
| 7    | sendtime       | bigint       | 通话发生时间     |
| 8    | duration       | varchar(16)  | 实际接通持续时长 |
| 9    | involveExplain | varchar(256) | 涉案说明         |

## 表: `storeinfo`：店铺信息

| 序号 | 字段名         | 类型         | 说明                  |
| ---- | -------------- | ------------ | --------------------- |
| 0    | evidenceId     | varchar(128) | 检材ID                |
| 1    | app_type       | char(40)     | 应用类型(外卖/电商)   |
| 2    | app_name       | char(40)     | 应用名称              |
| 3    | publisher_id   | varchar(32)  | 店铺发布者/店主账号ID |
| 4    | publisher_name | varchar(64)  | 发布者名称            |
| 5    | mall_id        | varchar(32)  | 入驻商城/店铺的唯一ID |
| 6    | delete_status  | char(2)      | 删除状态              |
| 7    | delete_time    | bigint       | 删除时间              |

## 表: `systeminfo`：设备信息

| 序号 | 字段名               | 类型         | 说明                           |
| ---- | -------------------- | ------------ | ------------------------------ |
| 0    | evidenceId           | varchar(128) | 检材ID                         |
| 1    | manufacturer         | varchar(128) | 设备硬件制造商(如Apple/Huawei) |
| 2    | model                | varchar(128) | 设备基础型号                   |
| 3    | realmodel            | varchar(128) | 设备具体/真实型号              |
| 4    | imei                 | varchar(64)  | 国际移动设备识别码(IMEI)       |
| 5    | imsi                 | varchar(64)  | 国际移动用户识别码(IMSI)       |
| 6    | meid                 | varchar(64)  | 移动设备识别码(MEID)           |
| 7    | phonenum             | char(100)    | 本机手机号码                   |
| 8    | timezone             | varchar(32)  | 设备设定的时区                 |
| 9    | osversion            | varchar(128) | 操作系统软件版本               |
| 10   | iccid                | varchar(128) | SIM卡集成电路卡识别码          |
| 11   | guid                 | varchar(128) | 全局唯一标识符                 |
| 12   | deviceID             | varchar(128) | 取证提取分配的设备ID           |
| 13   | deviceName           | varchar(128) | 用户给设备起的名字             |
| 14   | softwareversion      | varchar(128) | 固件软件版本                   |
| 15   | hardwareversion      | varchar(128) | 硬件修订版本                   |
| 16   | bluetoothmac         | varchar(64)  | 蓝牙模块MAC地址                |
| 17   | displayname          | varchar(64)  | 系统展示名称                   |
| 18   | lastbackupdate       | varchar(64)  | 最后一次系统备份日期           |
| 19   | producttype          | varchar(128) | 内部产品类型代号(如iPhone14,2) |
| 20   | productversion       | varchar(128) | 系统产品主版本号               |
| 21   | serialnumber         | varchar(128) | 设备序列号(SN)                 |
| 22   | uniqueIdentifier     | varchar(100) | 设备独立唯一标识(如UDID)       |
| 23   | itunesversion        | varchar(17)  | 同步使用的iTunes版本           |
| 24   | wifimac              | varchar(17)  | 无线网卡WiFi MAC地址           |
| 25   | buildversion         | varchar(32)  | 系统底层Build版本号            |
| 26   | appleid              | varchar(32)  | 绑定的主要Apple ID             |
| 27   | hostname             | varchar(128) | 网络主机名                     |
| 28   | isencrypted          | varchar(32)  | 备份/文件系统是否被加密        |
| 29   | lastitunesbackupTZ   | varchar(32)  | 最后一次电脑备份所在时区       |
| 30   | lastitunesbackupdate | varchar(32)  | 最后一次通过电脑备份的时间     |
| 31   | locationservices     | varchar(32)  | 系统级定位服务开关状态         |
| 32   | lastKnownICCID       | varchar(32)  | 最后已知插入的SIM卡ICCID       |
| 33   | lastKnownServingMcc  | varchar(32)  | 最后的移动国家代码(MCC)        |
| 34   | airdropID            | varchar(32)  | 隔空投送广播ID                 |
| 35   | simcardhistory       | varchar(256) | 历史插拔SIM卡记录列表          |
| 36   | bluetoothList        | varchar(32)  | 历史配对蓝牙设备列表指针       |
| 37   | recentWebSearches    | varchar(32)  | 系统级/Spotlight近期搜索记录   |
| 38   | preferencesInfo      | varchar(32)  | 关键偏好设置标识符             |

## 表: `tradeinfo`：交易信息

| 序号 | 字段名          | 类型         | 说明                      |
| ---- | --------------- | ------------ | ------------------------- |
| 0    | evidenceId      | varchar(128) | 检材ID                    |
| 1    | app_type        | char(40)     | 应用类型(金融/支付/理财)  |
| 2    | app_name        | char(40)     | 应用名称                  |
| 3    | account_id      | varchar(32)  | 账号ID                    |
| 4    | account         | varchar(64)  | 账号                      |
| 5    | regis_nickname  | varchar(256) | 账号注册昵称              |
| 6    | friend_id       | char(64)     | 交易对手方账号ID          |
| 7    | friend_account  | char(64)     | 交易对手方账号            |
| 8    | friend_nickname | char(64)     | 交易对手方昵称/企业名     |
| 9    | local_action    | char(2)      | 资金流水方向(流入/流出)   |
| 10   | business_time   | bigint       | 交易业务入账时间          |
| 11   | money           | INTEGER      | 交易金额(分/元)           |
| 12   | deal_status     | char(2)      | 交易处理状态(成功/退款等) |
| 13   | relafulldesc    | TEXT         | 账单详情/完整商品交易描述 |
| 14   | talk_id         | char(32)     | 关联聊天会话ID(如有)      |
| 15   | delete_status   | char(2)      | 删除状态                  |
| 16   | delete_time     | bigint       | 删除时间                  |

## 表: `wifiInfo`：wifi信息

| 序号 | 字段名            | 类型        | 说明                     |
| ---- | ----------------- | ----------- | ------------------------ |
| 0    | evidenceId        | varchar(64) | 检材ID                   |
| 1    | ssid              | varchar(64) | Wi-Fi网络名称(SSID)      |
| 2    | pwd               | varchar(32) | 保存的Wi-Fi明文密码      |
| 3    | encryption_method | varchar(32) | 加密方式(WPA/WPA2等)     |
| 4    | mac               | varchar(16) | 路由器硬件MAC地址(BSSID) |
| 5    | added_at          | bigint      | 该网络首次保存时间       |
| 6    | last_joined_time  | bigint      | 最近一次连接成功的时间   |
| 7    | delete_status     | char(2)     | 删除/忽略该网络状态      |
| 8    | delete_time       | bigint      | 删除/忽略时间            |
