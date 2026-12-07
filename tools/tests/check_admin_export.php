<?php
// Offline round trip: database rows -> real XLSX -> reader, no Telegram or live DB.
declare(strict_types=1);

use PhpOffice\PhpSpreadsheet\Cell\DataType;
use PhpOffice\PhpSpreadsheet\IOFactory;

$project = dirname(__DIR__, 2) . '/bots/faoxima-panel-bot';
require $project . '/vendor/autoload.php';
require $project . '/lib/AdminSpreadsheetExport.php';

function expect(bool $ok, string $message): void
{
    if (!$ok) {
        throw new RuntimeException($message);
    }
}

$db = new PDO('sqlite::memory:');
$db->exec('CREATE TABLE records(id TEXT, name TEXT, total INTEGER)');
$insert = $db->prepare('INSERT INTO records VALUES(?, ?, ?)');
$insert->execute(['001', 'سارا', 10]);
$insert->execute(['002', '=literal text', null]);
$path = null;
$sent = nmDeliverSpreadsheet($db->query('SELECT * FROM records ORDER BY id', PDO::FETCH_ASSOC),
    function ($file) use (&$path) {
        $path = $file;
        $book = IOFactory::load($file);
        $sheet = $book->getActiveSheet();
        expect($sheet->getHighestDataRow() === 3, 'Missing data row');
        expect($sheet->getCell('A1')->getValue() === 'id', 'Missing header');
        expect($sheet->getCell('A2')->getValue() === '001', 'First ID changed');
        expect($sheet->getCell('B2')->getValue() === 'سارا', 'First name changed');
        expect($sheet->getCell('C2')->getValue() === 10, 'Number changed');
        expect($sheet->getCell('B3')->getDataType() === DataType::TYPE_STRING, 'Database text interpreted as a formula');
        expect($sheet->getCell('B3')->getValue() === '=literal text', 'Literal changed');
        expect($sheet->getCell('C3')->getValue() === null, 'Null changed');
        $book->disconnectWorksheets();
    });
expect($sent && $path !== null && !file_exists($path), 'Successful delivery did not clean up');
expect(!nmDeliverSpreadsheet([], function () { throw new LogicException('Empty export delivered'); }), 'Non-empty result for empty data');
$expected = new RuntimeException('Delivery unavailable');
try {
    nmDeliverSpreadsheet([['id' => 1]], function ($file) use (&$path, $expected) {
        $path = $file;
        throw $expected;
    });
    throw new LogicException('Delivery failure suppressed');
} catch (RuntimeException $e) {
    expect($e === $expected && !file_exists($path), 'Failed delivery did not clean up');
}
echo "PASS: XLSX rows, types, empty result and cleanup on success/failure\n";
