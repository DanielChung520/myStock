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
-- Table structure for table `moving_avg_config`
--

DROP TABLE IF EXISTS `moving_avg_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `moving_avg_config` (
  `config_id` int NOT NULL AUTO_INCREMENT,
  `mav_type` enum('MA','MV') NOT NULL COMMENT '均線類型',
  `group_idx` int NOT NULL COMMENT '組別索引',
  `period` int NOT NULL COMMENT '週期值',
  `matype` int DEFAULT NULL COMMENT '0：SMA\n1：EMA',
  `activate` int DEFAULT NULL COMMENT '是否啟用，1=啟用，0或空值為不起用',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`config_id`),
  UNIQUE KEY `idx_type_group` (`mav_type`,`group_idx`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='移動平均配置表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `moving_avg_config`
--

LOCK TABLES `moving_avg_config` WRITE;
/*!40000 ALTER TABLE `moving_avg_config` DISABLE KEYS */;
INSERT INTO `moving_avg_config` VALUES (1,'MA',1,2,0,1,'2025-04-15 09:25:11'),(2,'MA',2,5,0,1,'2025-04-15 09:25:11'),(3,'MA',3,34,0,1,'2025-04-15 09:25:11'),(4,'MA',4,55,0,1,'2025-04-15 09:25:11'),(5,'MA',5,81,0,1,'2025-04-15 09:25:11'),(6,'MA',6,100,0,0,'2025-04-15 09:25:11'),(7,'MA',7,120,0,0,'2025-04-15 09:25:11'),(8,'MA',8,240,0,0,'2025-04-15 09:25:11'),(9,'MA',9,2,0,0,'2025-04-15 09:25:11'),(10,'MA',10,5,0,0,'2025-04-15 09:25:11'),(11,'MV',1,5,0,1,'2025-04-15 09:25:11'),(12,'MV',2,13,0,1,'2025-04-15 09:25:11'),(13,'MV',3,21,0,1,'2025-04-15 09:25:11'),(14,'MV',4,54,0,0,'2025-04-15 09:25:11'),(15,'MV',5,80,0,0,'2025-04-15 09:25:11');
/*!40000 ALTER TABLE `moving_avg_config` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-05-21 11:24:29
