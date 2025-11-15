-- MySQL dump 10.13  Distrib 8.0.41, for macos15 (x86_64)
--
-- Host: 127.0.0.1    Database: stk
-- ------------------------------------------------------
-- Server version	9.2.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `function_list`
--

DROP TABLE IF EXISTS `function_list`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `function_list` (
  `uid` varchar(50) NOT NULL,
  `no` varchar(45) DEFAULT NULL,
  `module` varchar(255) DEFAULT NULL,
  `item_cn` varchar(255) DEFAULT NULL,
  `item_en` varchar(255) DEFAULT NULL,
  `type` varchar(45) DEFAULT NULL,
  `level` int DEFAULT NULL,
  `icon` varchar(100) DEFAULT NULL,
  `route` varchar(128) DEFAULT NULL,
  `version` varchar(45) DEFAULT NULL,
  `create_at` varchar(45) DEFAULT NULL,
  `update_at` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`uid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `function_list`
--

LOCK TABLES `function_list` WRITE;
/*!40000 ALTER TABLE `function_list` DISABLE KEYS */;
INSERT INTO `function_list` VALUES ('14047cdd-8da0-4aa5-b68b-9c732b7cf6be','A.2.3','模組一','訂單歷史資料','','f',2,'','',NULL,NULL,NULL),('28ac46f3-8c93-482e-af5d-1846e4aa517c','A.1.3','股市觀察','台股歷史資料','Historical Data','f',2,'','stk/HistoricalData',NULL,NULL,NULL),('3f0d63c6-27c9-4590-b851-73a5804165ce','A.1.7','股市觀察','FinRL 模型訓練','','f',2,'','stk/FinRL-Model',NULL,NULL,NULL),('4c21c387-f1b7-43dd-bcbd-3ff69bf9bc22','B.1.2','模組二','廠區大樓節能管理',NULL,'f',2,'CorporateFare',NULL,NULL,NULL,NULL),('65e3b3fc-91d6-4fa6-b008-1953be7d36a3','X.1.1','公用模組','賬戶管理',NULL,'f',2,'Person','system/Accounts',NULL,NULL,NULL),('69a6c17a-6e59-4ef0-bbad-cad017d2065c','X.1','公用模組','系統設置',NULL,'f',1,'Settings',NULL,NULL,NULL,NULL),('6efa728a-453d-434d-98a6-0849ecfa439e','A.3.1','模組一','銷售區域基本資料',NULL,'f',2,'Map','Maps/Region',NULL,NULL,NULL),('79ce2c0d-7ec7-4dfb-aba2-0f67e187bec6','A.1.2.2','股市觀察','股票清單','Stock List','f',2,'','stk/StockList',NULL,NULL,NULL),('7c8e19a0-bf01-42a3-8167-3f3a21b61a74','B.1','模組二','經營看板',NULL,'f',1,'Dashboard',NULL,NULL,NULL,NULL),('828b9c49-d6de-45eb-b63d-116e66d5d8d5','A.1.2.1','模組一','台灣總部經營分析','','f',2,'','Maps/TwMap',NULL,NULL,NULL),('8cd267f7-5956-44cc-9a3a-69122e34ae74','A.1.6.2','股市觀察','RL模型訓練','','f',2,'','stk/RL-Model',NULL,NULL,NULL),('925a943f-f9a1-45d6-8fc8-29f6b25c5294','A.1.1.1','模組一','全區地圖組件','','sf',3,'','Maps/CompMap',NULL,NULL,NULL),('927a4d10-2f14-466b-b818-588427779b64','A.3','模組一','基本資料維護','','f',1,'','',NULL,NULL,NULL),('968b2085-f535-47cc-9b61-ce0d97f47b7d','A.3.3','模組一','客戶基本資料','','f',2,'','',NULL,NULL,NULL),('9a41373e-bf0f-483d-aa3f-4f7b26c763d0','C.1.1','能源碳資產服務平台','開發中',NULL,'f',1,'PausePresentation',NULL,NULL,NULL,NULL),('a752dc0b-b2b8-4778-9888-ead0d5193a38','X.1.6','公用模組','系統服務管理',NULL,'f',2,'MiscellaneousServices','system/FunctionOperator',NULL,NULL,NULL),('a9ade690-f5db-4b03-bb89-e2f399397c9d','A.3.4','模組一','供應商基本資料','','f',2,'','',NULL,NULL,NULL),('aae216cb-d144-4305-b2c8-a09f8212b1f2','A.1.5','股市觀察','股票分析','Ticker Analysis','f',2,'','stk/TickerAnalysis',NULL,NULL,NULL),('b2fac2cc-3b97-4f67-82ab-372216d9cb09','A.1','股市觀察','股市觀察','Dashboard','f',1,'Apps','energy/Dashboard',NULL,NULL,NULL),('b81986e0-5916-4d67-b20d-5039432ec8fe','A.2','模組一','資料收集與建模','','f',1,'MapsHomeWork','',NULL,NULL,NULL),('c29e2554-71ac-4e48-a408-e3c80ac97727','A.1.1','股市觀察','全球信息儀表板','Power Work Station Area','f',2,'Public','Maps/GlobalMaps',NULL,NULL,NULL),('c2b24fb5-5b9d-43ad-9002-1ddcf0a37017','A.1.6.1','股市觀察','RL環境參數設置','','f',2,'','stk/RL-EnvConfig',NULL,NULL,NULL),('ce50310f-3408-44a3-ad7a-ff5de1ddf29f','B.1.3','模組二','設備節能監控',NULL,'f',2,'Camera',NULL,NULL,NULL,NULL),('ce5c13ab-1aaf-4bfb-bf7d-b6e22c038a0a','B.1.4','模組二','每日進料碳排監控',NULL,'f',2,'ProductionQuantityLimits',NULL,NULL,NULL,NULL),('d36c4a7d-5517-446c-b190-abbc01c4447c','A.3.2','模組一','部門基本資料','Field Base Information','f',2,'Engineering','business/OrgDept',NULL,NULL,NULL),('de3177a5-e826-4e29-8337-39d4eff55676','B.1.1','模組二','碳足跡監控儀表盤',NULL,'f',2,'DataThresholding',NULL,NULL,NULL,NULL),('e86b0761-9c76-4790-94ab-5ef8bc10ca94','X.1.4','公用模組','授權管理',NULL,'f',2,'Security','system/RoleFunctions',NULL,NULL,NULL),('e9bb85cc-4d02-4aff-bc96-ef6ae52a9ea3','X.1.5','公用模組','信息管理',NULL,'f',2,'Notifications',NULL,NULL,NULL,NULL),('f1672894-24a2-424a-85f1-5b92204cf489','A.1.4','股市觀察','模型特征目標分析','Carbon Indicator Analysis','f',2,'Co2','stk/FeatureAnalysis',NULL,NULL,NULL),('f58d149f-c6f1-4ac6-b560-af529bf636d3','X.1.3','公用模組','功能管理','Funcion List','f',2,'ListAlt','system/FunctionList',NULL,NULL,NULL),('f9a47437-14a9-4dbc-8abb-9523dd47ad22','X.1.2','公用模組','角色管理',NULL,'f',2,'Workspaces','system/Roles',NULL,NULL,NULL);
/*!40000 ALTER TABLE `function_list` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-05-21 11:23:18
