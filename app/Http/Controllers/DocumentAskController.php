<?php

namespace App\Http\Controllers;

use App\Ai\Agents\DocumentAskAgent;
use Illuminate\Http\Request;

class DocumentAskController extends Controller
{
    public function ask(Request $request)
    {
        $request->validate([
            'question' => ['required','string','min:3','max:500']
        ]);

        $response = (new DocumentAskAgent)->prompt($request->input('question'));

        return response()->json([
            'answer' => $response->text
        ]);
    }
}
