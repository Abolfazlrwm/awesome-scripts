<?php
/* ==============================
 * 📬 Telegram: @Abolfazl_rwm — ⚠️ استفاده، ویرایش و بازنشر فقط با ذکر منبع مجاز است؛ حذف این اعتبار اجازه نمی‌شود.
 * Use, edit and redistribute only with attribution to @Abolfazl_rwm.
 * ============================== */

/*
به نام خداوند یکتا

سورس چت ناشناس نوشته شده توسط ابوالفضل کاج و منتشر شده در کانال آیرا تیم

لطفا درصورت انتشار آیدی نویسنده ذکر شود.

https://AbolfazlKaj [نویسنده]
https://Sourrce_Kade [منتشر کننده]
*/
include '../config.php';
//========================== // table creator // ==============================
mysqli_multi_query($connect, "CREATE TABLE `user` (
  `id` BIGINT(32) PRIMARY KEY,
  `amount` float DEFAULT '0',
  `step` VARCHAR(50) DEFAULT NULL,
  `data` TEXT DEFAULT NULL,
  `link` TEXT DEFAULT NULL,
  `name` TEXT DEFAULT NULL,
  `silent` TEXT DEFAULT 'false',
  `copy` TEXT DEFAULT 'false',
  `create_at` BIGINT DEFAULT NULL,
  `update_at` BIGINT DEFAULT NULL
  ) default charset = utf8mb4;
  -- Messages
  CREATE TABLE `messages` (
  `id` BIGINT(32) AUTO_INCREMENT PRIMARY KEY,
  `from` BIGINT(32) NOT NULL,
  `to` BIGINT(32) NOT NULL,
  `message` TEXT NOT NULL,
  `attachment` TEXT DEFAULT NULL,
  `attachment_type` TEXT DEFAULT NULL,
  `status` TEXT DEFAULT 'unseen',
  `message_id` TEXT DEFAULT NULL,
  `reply_message` TEXT DEFAULT NULL,
  `time` varchar(155) NOT NULL,
	`date` varchar(155) NOT NULL
  ) default charset = utf8mb4;
  -- Buy Table
  CREATE TABLE `buy` (
	`key` BIGINT(32) AUTO_INCREMENT PRIMARY KEY,
  `id` BIGINT(32) NOT NULL,
	`amount` BIGINT(32) NOT NULL,
	`ip` TEXT DEFAULT NULL,
  `time` varchar(155) NOT NULL,
	`date` varchar(155) NOT NULL
  ) default charset = utf8mb4;
  -- Channels Table
  CREATE TABLE `channels` (
	`idoruser` varchar(30) PRIMARY KEY,
	`link` varchar(200) NOT NULL
  ) default charset = utf8mb4;
  -- Admin Table
	CREATE TABLE `admin` (
	`admin` bigint(40) PRIMARY KEY
  ) default charset = utf8mb4;
  -- Block Table
  CREATE TABLE `block` (
  `id` BIGINT(32) NOT NULL
  ) default charset = utf8mb4;
  -- Block Table
  CREATE TABLE `block_user` (
  `from` BIGINT(32) NOT NULL,
  `to` BIGINT(32) NOT NULL
  ) default charset = utf8mb4;
  -- Send All Table
  CREATE TABLE `sendall` (
  `step` VARCHAR(20) DEFAULT NULL,
  `admin` BIGINT(32) DEFAULT NULL,
  `messageid` BIGINT(32) DEFAULT NULL,
	`text` TEXT DEFAULT NULL,
	`chat` VARCHAR(100) DEFAULT NULL,
	`sended` BIGINT(32) DEFAULT '0'
  ) default charset = utf8mb4;
  INSERT INTO `sendall` () VALUES ();
  INSERT INTO `admin` (`admin`) VALUES ('$admin')");
//========================== // Check connection // ==============================
if ($connect->connect_error) {
  die("خطا در ارتصال به خاطره :" . $connect->connect_error);
}
echo "دیتابیس متصل و نصب شد .";
/*
به نام خداوند یکتا

سورس چت ناشناس نوشته شده توسط ابوالفضل کاج و منتشر شده در کانال آیرا تیم

لطفا درصورت انتشار آیدی نویسنده ذکر شود.

https://AbolfazlKaj [نویسنده]
https://Sourrce_Kade [منتشر کننده]
*/
