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
-- Table structure for table `async_tasks`
--

DROP TABLE IF EXISTS `async_tasks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `async_tasks` (
  `id` varchar(36) NOT NULL,
  `task_type` varchar(50) NOT NULL COMMENT '任务类型，如：stock_analysis, data_download, model_training 等',
  `status` varchar(20) NOT NULL COMMENT 'pending, running, completed, error',
  `progress` float DEFAULT '0' COMMENT '0-100 进度百分比',
  `message` varchar(500) DEFAULT NULL COMMENT '任务消息或错误信息',
  `start_time` datetime DEFAULT CURRENT_TIMESTAMP,
  `end_time` datetime DEFAULT NULL,
  `created_by` varchar(50) DEFAULT NULL COMMENT '创建者',
  `task_metadata` json DEFAULT NULL COMMENT '任务元数据，如 {"total_stocks": 100, "processed_stocks": 50}',
  `parameters` json DEFAULT NULL COMMENT '任务参数，如 {"start_date": "2024-01-01", "end_date": "2024-03-20"}',
  `result` json DEFAULT NULL COMMENT '任务结果',
  PRIMARY KEY (`id`),
  KEY `idx_task_type` (`task_type`),
  KEY `idx_status` (`status`),
  KEY `idx_start_time` (`start_time`),
  KEY `idx_created_by` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='异步任务管理表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `async_tasks`
--

LOCK TABLES `async_tasks` WRITE;
/*!40000 ALTER TABLE `async_tasks` DISABLE KEYS */;
INSERT INTO `async_tasks` VALUES ('05367a8d-d595-4f3c-97d0-516088241646','data_download','completed',100,'執行完成','2025-05-08 07:24:58','2025-05-08 07:26:09',NULL,'{\"total_count\": 0, \"total_stocks\": 2238, \"processed_stocks\": 105}','{}','0'),('05754ee5-8845-49e7-a24b-1858f37f9fc3','rl_training','running',0.763359,'訓練進度: 1/100, 步數: 500, 總獎勵: -675437.20','2025-05-03 23:11:03',NULL,NULL,'{\"episode\": 1, \"epsilon\": 1.0, \"current_step\": 500, \"total_reward\": -675437.2001625, \"total_episodes\": 100}','{}',NULL),('0ac47dbe-21db-4d01-b271-6cd896ca59e9','rl_training','error',10,'執行出錯: \'margin_trading\'','2025-05-04 00:05:46','2025-05-04 00:05:47',NULL,'{\"stocks\": [\"2330.TW\", \"2464.TW\"]}','{}',NULL),('159a42f1-f6c5-49b6-8b27-fe2f22fc6986','data_download','completed',100,'執行完成','2025-05-08 07:38:52','2025-05-08 07:46:32',NULL,'{\"total_count\": 25205, \"total_stocks\": 2238, \"processed_stocks\": 2235}','{}','25205'),('1e82dc8a-6772-454f-aa9c-59de4c7d3a1e','rl_training','running',1.91603,'訓練進度: 2/100, 步數: 600, 總獎勵: -0.07','2025-05-03 23:01:58','2025-05-03 23:05:25',NULL,'{\"episode\": 2, \"epsilon\": 0.27714603575484437, \"current_step\": 600, \"total_reward\": -0.06787515367057045, \"total_episodes\": 100}','{}',NULL),('3a1d6017-07b8-476a-9636-f37bd5a28313','rl_training','stopping',1.76336,'正在停止任務...','2025-05-03 23:07:01',NULL,NULL,'{\"episode\": 2, \"epsilon\": 0.457510005540005, \"current_step\": 500, \"total_reward\": 286137.74939524976, \"total_episodes\": 100}','{}',NULL),('497340cb-e2b4-4d08-b489-c5f4eaaa6747','stock_analysis','error',0,'執行出錯: (pymysql.err.OperationalError) (1205, \'Lock wait timeout exceeded; try restarting transaction\')\n[SQL: DELETE FROM stock_analysis]\n(Background on this error at: https://sqlalche.me/e/20/e3q8)','2025-05-08 01:09:22','2025-05-08 01:10:35',NULL,'{}','{}',NULL),('538d2ab1-dda9-4abe-97d7-25ec8a169530','stock_analysis','stopping',0,'正在停止任務...','2025-05-08 01:08:11',NULL,NULL,'{}','{}',NULL),('77c2c1cf-6564-4735-abf3-bf14a3659b8d','stock_analysis','error',100,'執行出錯: (builtins.TypeError) Object of type StockAnalysis is not JSON serializable\n[SQL: UPDATE async_tasks SET message=%(message)s, end_time=%(end_time)s, result=%(result)s WHERE async_tasks.id = %(async_tasks_id)s]\n[parameters: [{\'end_time\': datetime.datetime(2025, 5, 8, 9, 32, 46, 354035), \'result\': {\'8131.TW\': [<StockAnalysis (transient 5551128704)>, <StockAnalysis (transien ... (106109285 characters truncated) ... ysis (transient 14435617824)>...','2025-05-08 07:49:11','2025-05-08 09:33:15',NULL,'{\"error_count\": 29, \"total_stocks\": 2238, \"success_count\": 2207, \"processed_stocks\": 2238}','{}',NULL),('8876c479-a1cc-402d-82c5-19acc93377ef','rl_training','running',99.7645,'訓練進度: 100/100, 步數: 500, 總獎勵: -23925.51','2025-05-04 00:35:52',NULL,NULL,'{\"episode\": 100, \"epsilon\": 0.049911691230058335, \"current_step\": 500, \"total_reward\": -23925.51252524995, \"total_episodes\": 100}','{}',NULL),('8e368c65-d775-427f-a397-151e1022c654','data_download','completed',100,'執行完成','2025-05-08 17:47:44','2025-05-08 17:54:49',NULL,'{\"total_count\": 2202, \"total_stocks\": 2238, \"processed_stocks\": 2217}','{}','2202'),('901b9c18-6171-4d2b-afbe-81b11cf839a0','data_download','completed',100,'執行完成','2025-05-07 22:32:41','2025-05-07 22:45:18',NULL,'{\"total_count\": 0, \"total_stocks\": 2238, \"processed_stocks\": 2238}','{}','0'),('94bdfae3-ed7c-4e2c-8fb3-ee3ebfe7bf38','stock_analysis','stopping',0.312779,'正在停止任務...','2025-05-08 23:36:35',NULL,NULL,'{\"error_count\": 0, \"total_stocks\": 2238, \"current_stock\": \"1594.TWO (日高)\", \"processed_stocks\": 7}','{}',NULL),('9c479c2f-3a20-461f-8c66-7026badfa567','stock_analysis','error',100,'執行出錯: (builtins.TypeError) Object of type StockAnalysis is not JSON serializable\n[SQL: UPDATE async_tasks SET message=%(message)s, end_time=%(end_time)s, result=%(result)s WHERE async_tasks.id = %(async_tasks_id)s]\n[parameters: [{\'result\': {\'8131.TW\': [<StockAnalysis (transient 5450725856)>, <StockAnalysis (transient 5450725424)>, <StockAnalysis (transient 5453115664)>, <Stock ... (106210279 characters truncated) ... 688016)>]}, \'message\': \'執行完成\'...','2025-05-08 23:42:18','2025-05-09 01:32:24',NULL,'{\"error_count\": 29, \"total_stocks\": 2238, \"success_count\": 2207, \"processed_stocks\": 2238}','{}',NULL),('9d3f1c9f-8bec-4e2f-a9ab-f091818371aa','rl_training','error',10,'執行出錯: StockTradingEnv.__init__() got an unexpected keyword argument \'config\'','2025-05-04 00:03:14','2025-05-04 00:03:14',NULL,'{\"stocks\": [\"2330.TW\", \"2464.TW\"]}','{}',NULL),('a95d9253-13ed-44e4-8117-05cec6f16262','stock_analysis','running',25.2011,'正在分析 4804.TWO (大略-KY)','2025-05-08 18:25:38',NULL,NULL,'{\"error_count\": 20, \"total_stocks\": 2238, \"current_stock\": \"4804.TWO (大略-KY)\", \"processed_stocks\": 564}','{}',NULL),('b209e9e5-e89d-45bd-86b1-d1e7947cb7d3','rl_training','error',10,'執行出錯: StockTradingEnv.__init__() got an unexpected keyword argument \'config\'','2025-05-04 00:02:39','2025-05-04 00:02:39',NULL,'{\"stocks\": [\"2330.TW\", \"2464.TW\"]}','{}',NULL),('bdadfa69-4dd1-4cce-95d8-f7b68b834f8b','rl_training','running',12.7634,'訓練進度: 13/100, 步數: 500, 總獎勵: 1345.74','2025-05-03 23:13:20','2025-05-03 23:57:20',NULL,'{\"episode\": 13, \"epsilon\": 0.049911691230058335, \"current_step\": 500, \"total_reward\": 1345.7388639995424, \"total_episodes\": 100}','{}',NULL),('d043e979-9017-463e-8d4a-8d8c593beb72','stock_analysis','stopping',64.9687,'正在停止任務...','2025-05-07 22:51:45',NULL,NULL,'{\"error_count\": 24, \"total_stocks\": 2238, \"current_stock\": \"6662.TWO (樂斯科)\", \"processed_stocks\": 1454}','{}',NULL),('d548b756-1f14-441e-bb65-3e47bba6a855','rl_training','error',3.45872,'執行出錯: float division by zero','2025-05-04 00:10:43','2025-05-04 00:20:29',NULL,'{\"episode\": 4, \"epsilon\": 0.049911691230058335, \"current_step\": 300, \"total_reward\": -483462.5948534998, \"total_episodes\": 100}','{}',NULL),('ec6463c0-4630-4e20-a66d-d733930f6a50','rl_training','error',2,'執行出錯: float division by zero','2025-05-04 00:28:56','2025-05-04 00:33:19',NULL,'{\"episode\": 2, \"metrics\": {\"win_rate\": 0.0, \"max_drawdown\": 0.3010205335539997, \"sharpe_ratio\": 0.0}, \"episode_time\": 148.82, \"total_reward\": -537.4451853636929, \"total_episodes\": 100, \"exploration_rate\": 0.21248679717794605}','{}',NULL),('fe0d82d8-339d-490a-be12-a9cf497a99a3','stock_analysis','error',100,'執行出錯: (builtins.TypeError) Object of type StockAnalysis is not JSON serializable\n[SQL: UPDATE async_tasks SET message=%(message)s, end_time=%(end_time)s, result=%(result)s WHERE async_tasks.id = %(async_tasks_id)s]\n[parameters: [{\'result\': {\'8131.TW\': [<StockAnalysis (transient 5473224512)>, <StockAnalysis (transient 5478457920)>, <StockAnalysis (transient 5464279040)>, <Stock ... (105105578 characters truncated) ... 6794608)>]}, \'message\': \'執行完成...','2025-05-08 01:14:30','2025-05-08 03:05:06',NULL,'{\"error_count\": 28, \"total_stocks\": 2238, \"success_count\": 2183, \"processed_stocks\": 2238}','{}',NULL);
/*!40000 ALTER TABLE `async_tasks` ENABLE KEYS */;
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
