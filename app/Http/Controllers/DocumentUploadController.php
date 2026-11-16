<?php

namespace App\Http\Controllers;

use App\Models\Document;
use App\Services\FileTextExtractor;
use App\Services\TextChunker;
use Illuminate\Http\Request;
use Laravel\Ai\Embeddings;
use Laravel\Ai\Enums\Lab;

class DocumentUploadController extends Controller
{
    public function store(Request $request)
    {
        $request->validate([
            'file' => ['required','file','mimes:pdf','max:10240']
        ]);

        $file = $request->file('file');
        $fileName = $file->getClientOriginalName();

        $text = FileTextExtractor::extract($file);

        if(trim($text)===''){
            return response()->json([
                'message' => 'No extractable text found.'
            ],422);
        }

        $chunks = TextChunker::chunker($text);
        if(empty($chunks))
        {
            return response()->json([
                'message' => 'No extractable text found!'
            ],422);   
        }

        $response = Embeddings::for($chunks)->generate(Lab::Ollama,'nomic-embed-text');

        foreach($chunks as $i => $chunkText)
        {
            Document::create([
                'source_file' => $fileName,
                'chunk_index' => $i,
                'content' => $chunkText,
                'embedding' => $response->embeddings[$i],
            ]);
        }

        return response()->json([
            'message' => "Indexed {$fileName} into ".count($chunks)." chunks", 
        ]);
    }
}
