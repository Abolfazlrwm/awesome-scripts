<?php

declare(strict_types=1);

use PhpOffice\PhpSpreadsheet\Cell\DataType;
use PhpOffice\PhpSpreadsheet\Spreadsheet;
use PhpOffice\PhpSpreadsheet\Writer\Xlsx;

/** Deliver a workbook synchronously, without leaving user or payment records in the web root. */
function nmDeliverSpreadsheet(iterable $rows, callable $deliver): bool
{
    $book = new Spreadsheet();
    $sheet = $book->getActiveSheet();
    $headers = null;
    $filename = null;
    $line = 2;
    try {
        foreach ($rows as $record) {
            if ($headers === null) {
                $headers = array_keys($record);
                foreach ($headers as $i => $name) {
                    $sheet->setCellValueExplicit([$i + 1, 1], (string) $name, DataType::TYPE_STRING);
                }
            }
            foreach ($headers as $i => $name) {
                $value = $record[$name];
                if (is_string($value)) {
                    // Preserve IDs with leading zeroes and treat database text as data, not formulas.
                    $sheet->setCellValueExplicit([$i + 1, $line], $value, DataType::TYPE_STRING);
                } elseif ($value !== null) {
                    $sheet->setCellValue([$i + 1, $line], $value);
                }
            }
            ++$line;
        }
        if ($headers === null) {
            return false;
        }
        $filename = tempnam(sys_get_temp_dir(), 'as-export-');
        if ($filename === false) {
            throw new RuntimeException('Cannot create private export file.');
        }
        (new Xlsx($book))->save($filename);
        $deliver($filename);
        return true;
    } finally {
        $book->disconnectWorksheets();
        if (is_string($filename) && is_file($filename)) {
            unlink($filename);
        }
    }
}
