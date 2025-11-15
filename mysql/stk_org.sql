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
-- Table structure for table `org`
--

DROP TABLE IF EXISTS `org`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `org` (
  `id` varchar(50) NOT NULL,
  `org_code` varchar(45) NOT NULL,
  `parent` varchar(45) DEFAULT NULL,
  `name` varchar(255) DEFAULT NULL,
  `name_cn` varchar(255) DEFAULT NULL,
  `type` varchar(45) DEFAULT NULL,
  `region` varchar(255) DEFAULT NULL,
  `area` varchar(255) DEFAULT NULL,
  `latitude` decimal(15,12) DEFAULT NULL,
  `longitude` decimal(15,12) DEFAULT NULL,
  `leader` varchar(45) DEFAULT NULL,
  `deputy` varchar(45) DEFAULT NULL,
  `void` varchar(45) DEFAULT NULL,
  `create_at` datetime DEFAULT NULL,
  `update_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `org`
--

LOCK TABLES `org` WRITE;
/*!40000 ALTER TABLE `org` DISABLE KEYS */;
INSERT INTO `org` VALUES ('01f7f1b6-b9c1-42a0-ab03-4711f4bac7bb','1211','21394654-012d-4093-a029-cb6adb89cd05','NewYork','紐約銷售處','P','North America','South Ozone Park, Queens, Queens County, 纽约/紐約, 纽约州 / 紐約州, 11420, 美利坚合众国/美利堅合眾國',40.670103500000,-73.819023100000,'Merlin','Kitty','N','2025-02-07 05:20:07','2025-02-14 15:08:26'),('0249260c-719b-40c4-9e13-47fa0ce78d3d','1212','21394654-012d-4093-a029-cb6adb89cd05','Los Angeles','洛杉磯銷售處','P','North America','12830 Columbia Way, Downey, CA 90242,USA',33.914694000000,-118.132840534881,'Ryan','Monica','N','2025-02-07 05:20:18','2025-02-14 15:08:49'),('1cc3f9a8-d7dd-422e-87d3-d07eee66faf8','1113','deaa3853-124d-484b-9d50-3b109b7b0844','SZ','深圳銷售處','P','Aisa','民治大道, 横岭, 民治街道, 龙华区, 深圳市, 广东省, 518110, 中国',22.605788451875,114.042801501869,'Ivy','Johnson','N','2025-02-07 05:19:47','2025-02-14 15:13:06'),('21394654-012d-4093-a029-cb6adb89cd05','1201','90a16d7a-46fd-4fae-abe2-8a9dd899e3c6','NA','北美銷售總部','C','North America','South Ozone Park, NY 11420',40.670103500000,-73.819023100000,'Lisa','Hanson','N','2025-02-07 05:19:57','2025-02-14 15:12:52'),('46d2fa05-77d8-4f25-8770-a83dbfae35bd','1112','deaa3853-124d-484b-9d50-3b109b7b0844','SH','上海區銷售處','P','Aisa','淮海中路, 瑞金一路, 瑞金二路街道, 上海市, 黄浦区, 上海市, 200003, 中国',31.221846700000,121.459833400000,'Amy','Tiffany','N','2025-02-07 05:19:37','2025-02-14 15:19:26'),('90a16d7a-46fd-4fae-abe2-8a9dd899e3c6','1001',NULL,'Sales HQ','銷售總部','E','Aisa','建八路, 碧河里, 中和區, 中坑, 新北市, 23511, 臺灣',24.998587900000,121.491061507883,'Johnny','Allen','N','2025-02-07 05:19:07','2025-02-14 15:20:32'),('d18901fe-77e7-496d-a5be-a5ad3f4df941','1111','deaa3853-124d-484b-9d50-3b109b7b0844','TW','台灣區銷售總處','P','Aisa','濱江街, 大佳里, 中山區, 下埤頭, 臺北市, 10465, 臺灣',25.072128078897,121.545771910103,'Emily','Rebecca','N','2025-02-07 05:19:27','2025-02-14 15:21:36'),('deaa3853-124d-484b-9d50-3b109b7b0844','1101','90a16d7a-46fd-4fae-abe2-8a9dd899e3c6','BCN','大中華銷售總部','C','Aisa','濱江街, 大佳里, 中山區, 下埤頭, 臺北市, 10465, 臺灣',25.072128078897,121.545771910103,'Goden','Terrence','N','2025-02-07 05:19:17','2025-02-14 15:22:12');
/*!40000 ALTER TABLE `org` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-05-21 11:24:06
