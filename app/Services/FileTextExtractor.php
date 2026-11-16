<?php

namespace App\Services;

use Illuminate\Http\UploadedFile;

class FileTextExtractor
{

    public static function extract(UploadedFile $file):string
    {
        $extension = strtolower($file->getClientOriginalExtension());

        switch($extension)
        {
            case 'pdf':
                return self::extractFromPdf($file);

            default:
                return '';    
        }
    }


    protected static function extractFromPdf(UploadedFile $file):string
    {
        $parser = new \Smalot\PdfParser\Parser();
        $pdf = $parser->parseFile($file->getPathname());

        return $pdf->getText();
    }
}