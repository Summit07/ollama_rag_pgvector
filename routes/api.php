<?php

use App\Http\Controllers\DocumentAskController;
use App\Http\Controllers\DocumentUploadController;
use Illuminate\Support\Facades\Route;

Route::post('upload', [DocumentUploadController::class, 'store']);
Route::get('ask', [DocumentAskController::class, 'ask']);