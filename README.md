# Macondo · 马孔多

[English](README.en.md)

用 Minecraft Java 1.21.11 复刻《百年孤独》里的马孔多。一百年并排站着，从东走到西：河边是清晨，广场是正午，车站是傍晚，再往西是下了四年多的雨。

![广场](docs/plaza.jpg)

镇上八百多个人都能搭话，有门的房子基本都能进，摆着三万多件家具和杂物，全图藏了八条小金鱼。对话、界面和物品名有中文、英文、西班牙文三种。

| | |
|---|---|
| ![吉卜赛人的营地](docs/camp.jpg) | ![下过一夜黄花的街](docs/yellow_flowers.jpg) |
| ![林子里的船](docs/galleon.jpg) | ![梅尔基亚德斯的羊皮卷](docs/parchments.jpg) |
| ![雨](docs/rain.jpg) | ![香蕉公司](docs/company.jpg) |

## 只想玩

到 [Releases](../../releases/latest) 下一个就行，两个里面装的东西一样：

- **Macondo-Launcher-1.0.1-windows.zip**：Windows 双击安装。解压以后双击 `双击安装 INSTALL.bat`，选游戏文件夹，它会新建一个叫 Macondo Launcher 的版本，别的版本不动。要先有一个能启动的 1.21.11。
- **Macondo-Launcher-1.0.1.mrpack**：整合包。给还能装整合包的启动器，比如 Prism、Modrinth App。

用 HMCL 的话，标题画面要是没有 Go to Macondo，就去这个版本的设置里打开“版本隔离”。

启动以后点 Go to Macondo。一开始是英文，点左下的地球图标换语言。内存给 4 GB 以上，卡就在“选项”的“视频设置”里关掉光影。

## 只想要其中一样

Releases 里也有拆开的：

| 文件 | 是什么 | 要配什么 |
|---|---|---|
| `Macondo-map.zip` | 地图存档，放进 `saves` | 必须装 `macondo-1.1.1.jar`，不然家具和人都不见，一存盘就没了 |
| `macondo-1.1.1.jar` | 模组：四百多件家具、镇上的人、音乐、天色、三种语言。没有地图也能单独用 | Fabric、[Fabric API](https://modrinth.com/mod/fabric-api)。要跟 Sodium 一起用，就得再装下面那个，不然家具和人画不出来 |
| `macondo-launcher-1.0.1.jar` | 模组：标题画面只留“去马孔多”，暂停菜单只留选项和退出，**单人、多人和局域网的入口会不见**；地图装在里面；让家具在 Sodium 和 Iris 里也画得出来 | 上面那个模组、[Sodium](https://modrinth.com/mod/sodium)、[Iris](https://modrinth.com/mod/iris) |
| `Macondo-Light-1.2.zip` | 光影：重写的水面、光束、反弹光、薄雾 | Iris 或 OptiFine |
| `Better-Bushy-Leaves-5.0-fixed-1.21.11.zip` | 材质包：蓬松的树叶，[原作者 dronko](https://modrinth.com/resourcepack/MRGNnVDf)，MIT 许可。原版的说明文件 1.21.11 认不出来，只改了那一个 | |

主材质包 [JICKLUS](https://modrinth.com/resourcepack/jicklus) 的作者 Jack 不许别人转发，请到他的页面下。

想用 OptiFine：在 Fabric 1.21.11 的 `mods` 里放 Fabric API、OptiFine 的 jar、[OptiFabric 的 1.21.x 那一支](https://github.com/Kynarain/OptiFabric-Reforged/tree/1.21.x)（`OptiFabric-2.2.16+mc1.21.11.jar`）和 `macondo-1.1.1.jar`，再把地图放进 `saves`。不要装 `macondo-launcher`。

## 想自己改

整座镇子是用程序盖的，这个仓库就是那些程序：

- `macondo`：生成器，一个个街区、家具、人物、台词。台词在 `lines.json`，三种语言在 `tongues.py` 旁边那几个 json。
- `mod`：主模组的 Java 源码。
- `launcher`：标题画面、Sodium 和 Iris 的接法、安装器、打包。
- `shader`：从 Complementary 4.7.2 做出 Macondo Light。
- `film`：拍宣传片的摄影机和剪辑。

怎么重新生成，写在 [BUILD.txt](BUILD.txt)。只能在 Windows 上生成。

## 说明白

- **作者**：Excels1or and Claude。Claude 是 AI，代码、地图、文字和音乐都是它写的。
- 书里没写的，店名、招牌、路人的话，大半是编的。英文和西班牙文没有给母语的人看过，发现错的请开 issue。
- 前面带 `*` 的二十五句是加夫列尔·加西亚·马尔克斯《百年孤独》的原句，出处写在镇上书店那本《出处》里，清单在 [macondo/quotes.py](macondo/quotes.py)。
- 按一个人玩做的，联机没有试过。

## 协议

- 代码：[MIT](LICENSE)。
- 地图、文字、音乐、模型、贴图、声音：[CC BY 4.0](LICENSE-CONTENT.md)，用的时候写上 Excels1or and Claude。
- 马尔克斯的二十五句原文**不在授权范围里**，权利属于他的继承人。
- 光影 Macondo Light 由 Complementary Shaders 4.7.2 修改而来，原作者 EminGT，基于 Capt Tatsu 的 BSL Shaders，照 Complementary Agreement 1.3 分发。它出了任何问题，请找这里，不要去找原作者。
- 图片里的材质包是 JICKLUS，作者 Jack。

非 Minecraft 官方产品，未经 Mojang 或微软批准，也与它们无关。
