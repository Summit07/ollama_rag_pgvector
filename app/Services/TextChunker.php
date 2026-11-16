<?php

namespace App\Services;

class TextChunker
{
    public static function chunker(string $text, int $chunkSize=1000, int $overlap=200):array
    {
        $chunks = [];
        $length = mb_strlen($text);
        $start = 0;

        while($start<$length)
        {
            $chunk = mb_substr($text, $start, $chunkSize);
            $chunks[] = trim($chunk);
            $start += $chunkSize - $overlap;
        }

        return array_values(array_filter($chunks, fn($value) => $value!==''));
    }
}