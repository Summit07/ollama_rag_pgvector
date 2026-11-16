<?php

namespace App\Ai\Agents;

use App\Models\Document;
use Laravel\Ai\Contracts\Agent;
use Laravel\Ai\Contracts\HasTools;
use Laravel\Ai\Contracts\Tool;
use Laravel\Ai\Promptable;
use Laravel\Ai\Providers\Tools\ProviderTool;
use Laravel\Ai\Tools\SimilaritySearch;
use Stringable;

class DocumentAskAgent implements Agent, HasTools
{
    use Promptable;

    /**
     * Get the instructions that the agent should follow.
     */
    public function instructions(): Stringable|string
    {
        return 'Answer questions using only information found via the document search tool. '
            .'If the search doesn\'t return anything relevant, say you don\'t know.';
    }


    /**
     * Get the tools available to the agent.
     *
     * @return list<Agent|Tool|ProviderTool>
     */
    public function tools(): iterable
    {
        return [
            SimilaritySearch::usingModel(
                model:Document::class,
                column: 'embedding',
                minSimilarity:0.4,
                limit:5
            )->withDescription('Search the uploaded document(s) for relevant passages.'),
        ];
    }
}
