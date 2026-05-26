-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1:3306
-- Generation Time: May 06, 2026 at 04:28 AM
-- Server version: 8.4.7
-- PHP Version: 8.3.28

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `resume`
--

-- --------------------------------------------------------

--
-- Table structure for table `applications`
--

DROP TABLE IF EXISTS `applications`;
CREATE TABLE IF NOT EXISTS `applications` (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int DEFAULT NULL,
  `job_id` int DEFAULT NULL,
  `status` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT 'Applied',
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `applications`
--

INSERT INTO `applications` (`id`, `student_id`, `job_id`, `status`) VALUES
(1, 8, 2, 'Accepted'),
(2, 10, 1, 'Accepted');

-- --------------------------------------------------------

--
-- Table structure for table `jobs`
--

DROP TABLE IF EXISTS `jobs`;
CREATE TABLE IF NOT EXISTS `jobs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `skills` text COLLATE utf8mb4_unicode_ci,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `jobs`
--

INSERT INTO `jobs` (`id`, `title`, `description`, `skills`) VALUES
(1, 'Python Backend Developer', 'TechNova Solutions is looking for a Python Backend Developer to build scalable web applications.\r\n\r\nResponsibilities:\r\n- Develop backend services using Python and Flask\r\n- Work with SQL databases\r\n- Build REST APIs\r\n- Collaborate with frontend developers.', 'Python, Flask, SQL, HTML, CSS, JavaScript'),
(2, 'Data Analyst', 'DataSphere Analytics is hiring a Data Analyst to analyze business data and generate insights.\r\n\r\nResponsibilities:\r\n- Analyze datasets\r\n- Build dashboards and reports\r\n- Work with statistical tools\r\n- Support business decision making\r\n', 'Python, SQL, Excel, Power BI, Data Analysis, Pandas'),
(3, 'Machine Learning Engineer', 'AI Vision Labs is looking for a Machine Learning Engineer to build intelligent systems.\r\n\r\nResponsibilities:\r\n- Build predictive models\r\n- Train machine learning algorithms\r\n- Analyze large datasets\r\n- Deploy AI models\r\n', 'Python, Machine Learning, TensorFlow, Pandas, NumPy, Deep Learning');

-- --------------------------------------------------------

--
-- Table structure for table `resumes`
--

DROP TABLE IF EXISTS `resumes`;
CREATE TABLE IF NOT EXISTS `resumes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int DEFAULT NULL,
  `filename` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `skills` text COLLATE utf8mb4_unicode_ci,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `resumes`
--

INSERT INTO `resumes` (`id`, `student_id`, `filename`, `skills`) VALUES
(1, 8, 'resume5_data_analyst.pdf', 'python,sql,data analysis,pandas'),
(2, 10, '📄 Project Summary.docx.pdf', 'python,java,sql,flask,html,css,javascript');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
CREATE TABLE IF NOT EXISTS `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `email` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `password` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `role` enum('admin','company','student') COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `name`, `email`, `password`, `role`) VALUES
(7, 'TechNova Solutions', 'technova@gmail.com', 't123', 'company'),
(1, 'Admin', 'admin@gmail.com', 'admin123', 'admin'),
(6, 'Seema', 'seema@gmail.com', 'see123', 'student'),
(8, 'Rahul', 'rahul@gmail.com', 'ra123', 'student'),
(9, 'DataSphere Analytics', 'datasphere@mail.com', 'dt123', 'company'),
(10, 'Anu K', 'ak@gmail.com', '123', 'student'),
(12, 'Ravi', 'xyz@gmail.com', '123', 'student');
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
