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
-- Temporary view structure for view `article_week_v`
--

DROP TABLE IF EXISTS `article_week_v`;
/*!50001 DROP VIEW IF EXISTS `article_week_v`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `article_week_v` AS SELECT 
 1 AS `period`,
 1 AS `keyword`,
 1 AS `frequency`,
 1 AS `positive`,
 1 AS `negative`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `article_quarter_v`
--

DROP TABLE IF EXISTS `article_quarter_v`;
/*!50001 DROP VIEW IF EXISTS `article_quarter_v`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `article_quarter_v` AS SELECT 
 1 AS `period`,
 1 AS `keyword`,
 1 AS `frequency`,
 1 AS `positive`,
 1 AS `negative`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `article_month_v`
--

DROP TABLE IF EXISTS `article_month_v`;
/*!50001 DROP VIEW IF EXISTS `article_month_v`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `article_month_v` AS SELECT 
 1 AS `period`,
 1 AS `keyword`,
 1 AS `frequency`,
 1 AS `positive`,
 1 AS `negative`*/;
SET character_set_client = @saved_cs_client;

--
-- Final view structure for view `article_week_v`
--

/*!50001 DROP VIEW IF EXISTS `article_week_v`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `article_week_v` AS select `subquery`.`period` AS `period`,`subquery`.`keyword` AS `keyword`,`subquery`.`frequency` AS `frequency`,`subquery`.`positive` AS `positive`,`subquery`.`negative` AS `negative` from (select concat(year(`articles`.`crawl_time`),'-W',lpad(week(`articles`.`crawl_time`,1),2,'0')) AS `period`,`articles`.`key_word` AS `keyword`,count(0) AS `frequency`,sum((case when (`articles`.`sentiment` = 'positive') then 1 else 0 end)) AS `positive`,sum((case when (`articles`.`sentiment` = 'negative') then 1 else 0 end)) AS `negative`,year(`articles`.`crawl_time`) AS `year_val`,week(`articles`.`crawl_time`,1) AS `week_val` from `articles` group by `period`,`articles`.`key_word`,`year_val`,`week_val`) `subquery` order by `subquery`.`period` desc,`subquery`.`keyword` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `article_quarter_v`
--

/*!50001 DROP VIEW IF EXISTS `article_quarter_v`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `article_quarter_v` AS select `subquery`.`period` AS `period`,`subquery`.`keyword` AS `keyword`,`subquery`.`frequency` AS `frequency`,`subquery`.`positive` AS `positive`,`subquery`.`negative` AS `negative` from (select concat(year(`articles`.`crawl_time`),'-Q',quarter(`articles`.`crawl_time`)) AS `period`,`articles`.`key_word` AS `keyword`,count(0) AS `frequency`,sum((case when (`articles`.`sentiment` = 'positive') then 1 else 0 end)) AS `positive`,sum((case when (`articles`.`sentiment` = 'negative') then 1 else 0 end)) AS `negative`,year(`articles`.`crawl_time`) AS `year_val`,quarter(`articles`.`crawl_time`) AS `quarter_val` from `articles` group by `period`,`articles`.`key_word`,`year_val`,`quarter_val`) `subquery` order by `subquery`.`period` desc,`subquery`.`keyword` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `article_month_v`
--

/*!50001 DROP VIEW IF EXISTS `article_month_v`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `article_month_v` AS select date_format(`articles`.`crawl_time`,'%Y-%m') AS `period`,`articles`.`key_word` AS `keyword`,count(0) AS `frequency`,sum((case when (`articles`.`sentiment` = 'positive') then 1 else 0 end)) AS `positive`,sum((case when (`articles`.`sentiment` = 'negative') then 1 else 0 end)) AS `negative` from `articles` group by `period`,`articles`.`key_word` order by `period` desc,`keyword` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-05-21 11:24:29
