# ElevenLabs API — Endpoint Map

Sumber: spesifikasi OpenAPI resmi publik `https://api.elevenlabs.io/openapi.json` (disimpan sebagai `openapi.json` di folder ini; title "ElevenLabs API Documentation", version 1.0).

## Ringkasan

- Total path: **428**
- Total operasi: **583**
- Grup (tag utama): **38**
- Operasi yang mendeklarasikan parameter header `xi-api-key`: **579**
- Operasi TANPA parameter `xi-api-key` sama sekali: **4**

Catatan klasifikasi auth: spesifikasi ini tidak memakai field `security` OpenAPI sama sekali (tidak ada `securitySchemes` dan tidak ada field `security` per operasi). Sebagai gantinya, hampir semua operasi mendeklarasikan parameter header opsional `xi-api-key` yang deskripsinya berbunyi: *"This is required by most endpoints to access our API programmatically."* Jadi kolom **Auth (spec)** di bawah berarti: `xi-api-key` = parameter key dideklarasikan di spesifikasi (praktiknya wajib untuk mayoritas endpoint); `—` = tidak dideklarasikan (kandidat publik menurut spesifikasi). Perilaku nyata tanpa key dicatat dari probe langsung — lihat `data/auth_walls.md` dan `data/samples/`.

### Operasi per grup

| Grup | Operasi |
|---|---:|
| Agents Platform | 208 |
| smb | 86 |
| workspace | 33 |
| (untagged) | 29 |
| studio | 23 |
| voices | 21 |
| dubbing | 20 |
| Dubbing | 17 |
| Customer Support | 15 |
| pvc-voices | 14 |
| Flows | 14 |
| productions | 11 |
| Pronunciation Dictionary | 9 |
| Realtime | 8 |
| Conversational AI | 7 |
| music-generation | 7 |
| Speech Engine | 6 |
| speech-history | 5 |
| text-to-voice | 5 |
| music-finetunes | 5 |
| audio-isolation | 4 |
| text-to-speech | 4 |
| text-to-dialogue | 4 |
| audio-native | 4 |
| Assets | 4 |
| speech-to-text | 3 |
| access:all | 3 |
| samples | 2 |
| voice-changer | 2 |
| Agents Workspace Analytics | 2 |
| sound-generation | 1 |
| audio-effects | 1 |
| models | 1 |
| content-provenance | 1 |
| video-to-music | 1 |
| Single Use Token | 1 |
| forced-alignment | 1 |
| Agents Insights | 1 |

### Operasi tanpa parameter `xi-api-key` (menurut spesifikasi)

- `GET /v1/voices/settings/default` — Get Default Voice Settings.
- `POST /v1/convai/conversations/{conversation_id}/feedback` — Send Conversation Feedback
- `POST /v1/convai/llm-usage/calculate` — Calculate Expected Llm Usage
- `GET /docs` — Redirect To Mintlify

---

## Agents Platform (208)

### `POST /v1/convai/agent-testing/bulk-move`
- Ringkasan: Bulk Move Tests To Folder
- operationId: `agent_testing_bulk_move_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agent-testing/folders`
- Ringkasan: Create Agent Test Folder
- operationId: `create_agent_test_folder_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/agent-testing/folders/{folder_id}`
- Ringkasan: Delete Agent Test Folder
- operationId: `delete_agent_test_folder_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `folder_id` (path, wajib), `force` (query, opsional)
- Respons: 204, 422

### `GET /v1/convai/agent-testing/folders/{folder_id}`
- Ringkasan: Get Agent Test Folder By Id
- operationId: `get_agent_test_folder_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `folder_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/agent-testing/folders/{folder_id}`
- Ringkasan: Update Agent Test Folder
- operationId: `update_agent_test_folder_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `folder_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agent/{agent_id}/knowledge-base/size`
- Ringkasan: Returns The Size Of The Agent'S Knowledge Base
- operationId: `get_agent_knowledge_base_size`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/agent/{agent_id}/llm-usage/calculate`
- Ringkasan: Calculate Expected Llm Usage For An Agent
- operationId: `get_agent_llm_expected_cost_calculation`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents`
- Ringkasan: List Agents
- operationId: `get_agents_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `search` (query, opsional), `archived` (query, opsional), `show_only_owned_agents` (query, opsional), `created_by_user_id` (query, opsional), `tags` (query, opsional), `sort_direction` (query, opsional), `sort_by` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/agents/create`
- Ringkasan: Create Agent
- operationId: `create_agent_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `enable_versioning` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/summaries`
- Ringkasan: Get Agent Summaries
- operationId: `get_agent_summaries_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_ids` (query, wajib)
- Respons: 200, 422

### `DELETE /v1/convai/agents/{agent_id}`
- Ringkasan: Delete Agent
- operationId: `delete_agent_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `force` (query, opsional)
- Respons: 200, 204, 422

### `GET /v1/convai/agents/{agent_id}`
- Ringkasan: Get Agent
- operationId: `get_agent_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `version_id` (query, opsional), `branch_id` (query, opsional), `include_procedure_generated_workflow_elements` (query, opsional)
- Respons: 200, 422

### `PATCH /v1/convai/agents/{agent_id}`
- Ringkasan: Patches An Agent Settings
- operationId: `patch_agent_settings_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `enable_versioning_if_not_enabled` (query, opsional), `branch_id` (query, opsional), `include_procedure_generated_workflow_elements` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/avatar`
- Ringkasan: Post Agent Avatar
- operationId: `post_agent_avatar_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/branches`
- Ringkasan: List Agent Branches
- operationId: `get_branches_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `include_archived` (query, opsional), `limit` (query, opsional), `page` (query, opsional), `include_commit_status` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/branches`
- Ringkasan: Create A New Branch
- operationId: `create_branch_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/branches/{branch_id}`
- Ringkasan: Get Agent Branch
- operationId: `get_branch_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/agents/{agent_id}/branches/{branch_id}`
- Ringkasan: Update Agent Branch
- operationId: `update_branch_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/branches/{branch_id}/procedures`
- Ringkasan: List Procedures
- operationId: `list_procedures_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib), `agent_version_id` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/branches/{branch_id}/procedures`
- Ringkasan: Create Procedure
- operationId: `create_procedure_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/compile`
- Ringkasan: Legacy: Compile Procedures
- operationId: `compile_procedures_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib)
- Respons: 200, 400, 422

### `DELETE /v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}`
- Ringkasan: Remove Procedure
- operationId: `remove_procedure_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib), `procedure_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}`
- Ringkasan: Get Procedure
- operationId: `get_procedure_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib), `procedure_id` (path, wajib), `version_id` (query, opsional), `agent_version_id` (query, opsional)
- Respons: 200, 422

### `DELETE /v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}/draft`
- Ringkasan: Delete Procedure Draft
- operationId: `delete_procedure_draft_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib), `procedure_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}/draft`
- Ringkasan: Get Procedure Draft
- operationId: `get_procedure_draft_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib), `procedure_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}/draft`
- Ringkasan: Update Procedure Draft
- operationId: `update_procedure_draft_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib), `procedure_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `PATCH /v1/convai/agents/{agent_id}/branches/{branch_id}/procedures/{procedure_id}/visibility`
- Ringkasan: Update Procedure Visibility
- operationId: `update_procedure_visibility_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib), `procedure_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/branches/{branch_id}/rebase`
- Ringkasan: Rebase A Branch Onto Main
- operationId: `rebase_branch_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib), `source_branch_id` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/branches/{branch_id}/rebase-preview`
- Ringkasan: Preview Rebased Configuration
- operationId: `rebase_preview_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (path, wajib), `source_branch_id` (query, opsional), `include_procedure_generated_workflow_elements` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/branches/{source_branch_id}/merge`
- Ringkasan: Merge A Branch Into A Target Branch
- operationId: `merge_branch_into_target`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `source_branch_id` (path, wajib), `target_branch_id` (query, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/branches/{source_branch_id}/merge-preview`
- Ringkasan: Preview Merged Configuration
- operationId: `merge_preview_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `source_branch_id` (path, wajib), `target_branch_id` (query, wajib), `force` (query, opsional), `include_procedure_generated_workflow_elements` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/deployments`
- Ringkasan: List Agent Deployments
- operationId: `list_agent_deployments_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `page` (query, opsional), `page_size` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/deployments`
- Ringkasan: Create Or Update Deployments
- operationId: `create_agent_deployment_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/agents/{agent_id}/drafts`
- Ringkasan: Delete Agent Draft
- operationId: `delete_agent_draft_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (query, wajib)
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/drafts`
- Ringkasan: Create Agent Draft
- operationId: `create_agent_draft_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (query, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/duplicate`
- Ringkasan: Duplicate Agent
- operationId: `duplicate_agent_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/agents/{agent_id}/hold-audio`
- Ringkasan: Delete Agent Hold Audio
- operationId: `delete_agent_hold_audio_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/hold-audio`
- Ringkasan: Post Agent Hold Audio
- operationId: `post_agent_hold_audio_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/knowledge-base/rag-query`
- Ringkasan: Query Agent Knowledge Base Rag
- operationId: `query_agent_knowledge_base_rag_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `branch_id` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/link`
- Ringkasan: Get Shareable Agent Link
- operationId: `get_agent_link_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/merge-proposals`
- Ringkasan: List Proposals
- operationId: `list_merge_proposals_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `status` (query, opsional), `source_branch_id` (query, opsional), `target_branch_id` (query, opsional), `search` (query, opsional), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/merge-proposals`
- Ringkasan: Create A Merge Proposal
- operationId: `create_merge_proposal_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}`
- Ringkasan: Get A Merge Proposal
- operationId: `get_merge_proposal_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `merge_proposal_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}`
- Ringkasan: Update A Merge Proposal
- operationId: `update_merge_proposal_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `merge_proposal_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}/comments`
- Ringkasan: Comment On A Merge Proposal
- operationId: `add_merge_proposal_comment_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `merge_proposal_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}/merge`
- Ringkasan: Merge A Merge Proposal
- operationId: `accept_merge_proposal_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `merge_proposal_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/merge-proposals/{merge_proposal_id}/reviews`
- Ringkasan: Review A Merge Proposal
- operationId: `submit_merge_proposal_review_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `merge_proposal_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/simulate-conversation`
- Ringkasan: Simulates A Conversation
- operationId: `run_conversation_simulation_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/simulate-conversation/stream`
- Ringkasan: Simulates A Conversation (Stream)
- operationId: `run_conversation_simulation_route_stream`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/subagent-dependents`
- Ringkasan: Get Agent Subagent Dependents
- operationId: `get_agent_subagent_dependents_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `DELETE /v1/convai/agents/{agent_id}/user-memory/entities/{entity_id}`
- Ringkasan: Delete User Memory Entity
- operationId: `delete_user_memory_entity_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `entity_id` (path, wajib)
- Respons: 204, 422

### `POST /v1/convai/agents/{agent_id}/user-memory/erase`
- Ringkasan: Erase User Memory
- operationId: `erase_user_memory_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/user-memory/export`
- Ringkasan: Export User Memory
- operationId: `export_user_memory_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/agents/{agent_id}/user-memory/facts/{fact_id}`
- Ringkasan: Delete User Memory Fact
- operationId: `delete_user_memory_fact_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `fact_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/convai/agents/{agent_id}/versions/{version_id}`
- Ringkasan: Get Agent Version Metadata
- operationId: `get_version_metadata_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `version_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/widget`
- Ringkasan: Get Agent Widget Config
- operationId: `get_agent_widget_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `conversation_signature` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/analysis-items`
- Ringkasan: List Analysis Items
- operationId: `list_analysis_items_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `search` (query, opsional), `page_size` (query, opsional), `kind` (query, opsional), `analysis_item_ids` (query, opsional), `created_by_user_id` (query, opsional), `sort_direction` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/analysis-items`
- Ringkasan: Create Analysis Item
- operationId: `create_analysis_item_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/analysis-items/{analysis_item_id}`
- Ringkasan: Delete Analysis Item
- operationId: `delete_analysis_item_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `analysis_item_id` (path, wajib), `force` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/analysis-items/{analysis_item_id}`
- Ringkasan: Get Analysis Item
- operationId: `get_analysis_item_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `analysis_item_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/analysis-items/{analysis_item_id}`
- Ringkasan: Update Analysis Item
- operationId: `update_analysis_item_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `analysis_item_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `PATCH /v1/convai/analysis-items/{analysis_item_id}/attachments`
- Ringkasan: Update Analysis Item Attachments
- operationId: `update_analysis_item_attachments_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `analysis_item_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/analysis-items/{analysis_item_id}/copy`
- Ringkasan: Copy Analysis Item
- operationId: `copy_analysis_item_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `analysis_item_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/analysis-items/{analysis_item_id}/dependent-agents`
- Ringkasan: Get Analysis Item Dependent Agents
- operationId: `get_analysis_item_dependent_agents_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `analysis_item_id` (path, wajib), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/analysis-items/{analysis_item_id}/versions`
- Ringkasan: List Analysis Item Versions
- operationId: `list_analysis_item_versions_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `analysis_item_id` (path, wajib), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/analytics/live-count`
- Ringkasan: Get Live Count
- operationId: `get_live_count`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (query, opsional), `agent_ids` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/batch-calling/submit`
- Ringkasan: Submit A Batch Call Request.
- operationId: `create_batch_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/batch-calling/workspace`
- Ringkasan: Get All Batch Calls For A Workspace.
- operationId: `get_workspace_batch_calls`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `limit` (query, opsional), `last_doc` (query, opsional), `agent_id` (query, opsional)
- Respons: 200, 422

### `DELETE /v1/convai/batch-calling/{batch_id}`
- Ringkasan: Delete A Batch Call.
- operationId: `delete_batch_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `batch_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/convai/batch-calling/{batch_id}`
- Ringkasan: Get A Batch Call By Id.
- operationId: `get_batch_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `batch_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/batch-calling/{batch_id}/cancel`
- Ringkasan: Cancel A Batch Call.
- operationId: `cancel_batch_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `batch_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/batch-calling/{batch_id}/export`
- Ringkasan: Export Batch Call Results
- operationId: `export_batch_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `batch_id` (path, wajib), `limit` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/batch-calling/{batch_id}/retry`
- Ringkasan: Retry A Batch Call.
- operationId: `retry_batch_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `batch_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/conversation/get-signed-url`
- Ringkasan: Get Signed Url
- operationId: `get_conversation_signed_link`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (query, wajib), `include_conversation_id` (query, opsional), `branch_id` (query, opsional), `version_id` (query, opsional), `environment` (query, opsional), `debug_events_request` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/conversation/get_signed_url`
- Ringkasan: Get Signed Url
- operationId: `get_signed_url_deprecated`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (query, wajib), `include_conversation_id` (query, opsional), `branch_id` (query, opsional), `version_id` (query, opsional), `environment` (query, opsional), `debug_events_request` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/conversation/token`
- Ringkasan: Get Webrtc Token
- operationId: `get_livekit_token`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (query, wajib), `participant_name` (query, opsional), `branch_id` (query, opsional), `version_id` (query, opsional), `environment` (query, opsional), `debug_events_request` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/conversations`
- Ringkasan: Get Conversations
- operationId: `get_conversation_histories_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `agent_id` (query, opsional), `visited_agent_ids` (query, opsional), `visited_agent_branch_ids` (query, opsional), `triggered_procedure_ids` (query, opsional), `call_successful` (query, opsional), `call_start_before_unix` (query, opsional), `call_start_after_unix` (query, opsional), `call_duration_min_secs` (query, opsional), `call_duration_max_secs` (query, opsional), `rating_max` (query, opsional), `rating_min` (query, opsional), `has_feedback_comment` (query, opsional), `user_id` (query, opsional), `evaluation_params` (query, opsional), `data_collection_params` (query, opsional), `dynamic_variable_params` (query, opsional), `data_collection_filter` (query, opsional), `dynamic_variable_filter` (query, opsional), `data_collection_ids` (query, opsional), `evaluation_criteria_ids` (query, opsional), `tool_names` (query, opsional), `tool_names_successful` (query, opsional), `tool_names_errored` (query, opsional), `tool_ids` (query, opsional), `tool_ids_successful` (query, opsional), `tool_ids_errored` (query, opsional), `include_invalid_tool_calls` (query, opsional), `main_languages` (query, opsional), `phone_number_ids` (query, opsional), `whatsapp_phone_number_ids` (query, opsional), `page_size` (query, opsional), `summary_mode` (query, opsional), `search` (query, opsional), `conversation_initiation_source` (query, opsional), `text_only` (query, opsional), `conversation_product_type` (query, opsional), `branch_id` (query, opsional), `version_id` (query, opsional), `parent_conversation_id` (query, opsional), `topic_ids` (query, opsional), `exclude_statuses` (query, opsional), `tag_ids` (query, opsional), `workflow_node_entered_id` (query, opsional), `termination_reasons` (query, opsional), `guardrail_types` (query, opsional), `custom_guardrail_names` (query, opsional), `sort_direction` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/conversations`
- Ringkasan: Create Conversation
- operationId: `create_agent_conversation_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/conversations/messages/smart-search`
- Ringkasan: Smart Search Conversation Messages
- operationId: `smart_search_conversation_messages_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `text_query` (query, wajib), `agent_id` (query, opsional), `branch_id` (query, opsional), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/conversations/messages/text-search`
- Ringkasan: Text Search Conversation Messages
- operationId: `text_search_conversation_messages_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `text_query` (query, wajib), `agent_id` (query, opsional), `visited_agent_ids` (query, opsional), `visited_agent_branch_ids` (query, opsional), `triggered_procedure_ids` (query, opsional), `call_successful` (query, opsional), `call_start_before_unix` (query, opsional), `call_start_after_unix` (query, opsional), `call_duration_min_secs` (query, opsional), `call_duration_max_secs` (query, opsional), `rating_max` (query, opsional), `rating_min` (query, opsional), `has_feedback_comment` (query, opsional), `user_id` (query, opsional), `evaluation_params` (query, opsional), `data_collection_params` (query, opsional), `dynamic_variable_params` (query, opsional), `tool_names` (query, opsional), `tool_names_successful` (query, opsional), `tool_names_errored` (query, opsional), `tool_ids` (query, opsional), `tool_ids_successful` (query, opsional), `tool_ids_errored` (query, opsional), `include_invalid_tool_calls` (query, opsional), `main_languages` (query, opsional), `phone_number_ids` (query, opsional), `whatsapp_phone_number_ids` (query, opsional), `exclude_statuses` (query, opsional), `termination_reasons` (query, opsional), `page_size` (query, opsional), `summary_mode` (query, opsional), `conversation_initiation_source` (query, opsional), `text_only` (query, opsional), `conversation_product_type` (query, opsional), `branch_id` (query, opsional), `version_id` (query, opsional), `topic_ids` (query, opsional), `sort_by` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/conversations/resolve`
- Ringkasan: Resolve Conversation Reference
- operationId: `resolve_conversation_reference_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (query, wajib), `reference` (query, wajib)
- Respons: 200, 422

### `DELETE /v1/convai/conversations/{conversation_id}`
- Ringkasan: Delete Conversation
- operationId: `delete_conversation_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/conversations/{conversation_id}`
- Ringkasan: Get Conversation Details
- operationId: `get_conversation_history_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib), `format` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/conversations/{conversation_id}/audio`
- Ringkasan: Get Conversation Audio
- operationId: `get_conversation_audio_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/conversations/{conversation_id}/feedback`
- Ringkasan: Send Conversation Feedback
- operationId: `post_conversation_feedback_route`
- Auth (spec): — (tidak dideklarasikan)
- Parameter: `conversation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/conversations/{conversation_id}/files`
- Ringkasan: Upload File
- operationId: `upload_file_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `DELETE /v1/convai/conversations/{conversation_id}/files/{file_id}`
- Ringkasan: Delete File Upload
- operationId: `cancel_file_upload_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `file_id` (path, wajib), `conversation_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/conversations/{conversation_id}/files/{file_id}`
- Ringkasan: Get Conversation File
- operationId: `get_conversation_file_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib), `file_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/conversations/{conversation_id}/messages`
- Ringkasan: Send Conversation Message
- operationId: `send_conversation_message_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 202, 422

### `POST /v1/convai/conversations/{conversation_id}/messages/stream`
- Ringkasan: Send Conversation Message Stream
- operationId: `send_conversation_message_stream_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/conversations/{conversation_id}/sip-messages`
- Ringkasan: Get Sip Messages For A Conversation
- operationId: `get_conversation_sip_messages`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/conversations/{conversation_id}/stop`
- Ringkasan: Stop Conversation Turn
- operationId: `stop_conversation_turn_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 202, 422

### `GET /v1/convai/conversations/{conversation_id}/summary`
- Ringkasan: Get Conversation Summary
- operationId: `get_conversation_summary_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib), `max_messages` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/conversations/{conversation_id}/tags`
- Ringkasan: Assign Conversation Tags
- operationId: `assign_conversation_tags_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Request body: application/json
- Respons: 204, 422

### `DELETE /v1/convai/conversations/{conversation_id}/tags/{tag_id}`
- Ringkasan: Unassign Conversation Tag
- operationId: `unassign_conversation_tag_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib), `tag_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/convai/conversations/{conversation_id}/turns/{turn_id}`
- Ringkasan: Get Conversation Turn
- operationId: `get_conversation_turn_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib), `turn_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/conversations/{conversation_id}/turns/{turn_id}/events`
- Ringkasan: Stream Conversation Turn Events
- operationId: `stream_conversation_turn_events_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib), `turn_id` (path, wajib), `Last-Event-ID` (header, opsional)
- Respons: 200, 422

### `GET /v1/convai/environment-variables`
- Ringkasan: List Environment Variables
- operationId: `list_environment_variables`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `label` (query, opsional), `environment` (query, opsional), `type` (query, opsional)
- Respons: 200, 400, 422

### `POST /v1/convai/environment-variables`
- Ringkasan: Create Environment Variable
- operationId: `create_environment_variable`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 400, 409, 422

### `DELETE /v1/convai/environment-variables/{env_var_id}`
- Ringkasan: Delete Environment Variable
- operationId: `delete_environment_variable`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `env_var_id` (path, wajib)
- Respons: 204, 404, 409, 422

### `GET /v1/convai/environment-variables/{env_var_id}`
- Ringkasan: Get Environment Variable
- operationId: `get_environment_variable`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `env_var_id` (path, wajib)
- Respons: 200, 404, 422

### `PATCH /v1/convai/environment-variables/{env_var_id}`
- Ringkasan: Update Environment Variable
- operationId: `update_environment_variable`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `env_var_id` (path, wajib)
- Request body: application/json
- Respons: 200, 400, 404, 422

### `GET /v1/convai/environments`
- Ringkasan: List Environments
- operationId: `list_environments`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/convai/environments`
- Ringkasan: Create Environment
- operationId: `create_environment`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 400, 409, 422

### `DELETE /v1/convai/environments/{environment}`
- Ringkasan: Delete Environment
- operationId: `delete_environment`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `environment` (path, wajib)
- Respons: 204, 400, 404, 422

### `POST /v1/convai/exotel/outbound-call`
- Ringkasan: Handle An Outbound Call Via Exotel
- operationId: `handle_exotel_outbound_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/knowledge-base`
- Ringkasan: Get Knowledge Base List
- operationId: `get_knowledge_base_list_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `search` (query, opsional), `show_only_owned_documents` (query, opsional), `created_by_user_id` (query, opsional), `types` (query, opsional), `parent_folder_id` (query, opsional), `ancestor_folder_id` (query, opsional), `folders_first` (query, opsional), `sort_direction` (query, opsional), `sort_by` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/knowledge-base`
- Ringkasan: Add To Knowledge Base
- operationId: `add_documentation_to_knowledge_base`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (query, opsional)
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/bulk-delete`
- Ringkasan: Bulk Delete Knowledge Base Documents
- operationId: `post_knowledge_base_bulk_delete_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/dependent-agents`
- Ringkasan: Get Dependent Agents For Multiple Documents
- operationId: `get_knowledge_base_bulk_dependent_agents_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dependent_type` (query, opsional), `page_size` (query, opsional), `cursor` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/file`
- Ringkasan: Create File Document
- operationId: `create_file_document_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/rag-index`
- Ringkasan: Get Rag Index Overview.
- operationId: `get_rag_index_overview`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/rag-index`
- Ringkasan: Compute Rag Indexes In Batch
- operationId: `get_or_create_rag_indexes`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/search`
- Ringkasan: Search Knowledge Base Content
- operationId: `search_knowledge_base_content_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `query` (query, wajib), `page_size` (query, opsional), `types` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/summaries`
- Ringkasan: Get Knowledge Base Summaries By Ids
- operationId: `get_agent_knowledge_base_summaries_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `document_ids` (query, wajib)
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/text`
- Ringkasan: Create Text Document
- operationId: `create_text_document_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/url`
- Ringkasan: Create Url Document
- operationId: `create_url_document_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/knowledge-base/{documentation_id}`
- Ringkasan: Delete Knowledge Base Document Or Folder
- operationId: `delete_knowledge_base_document`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib), `force` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/{documentation_id}`
- Ringkasan: Get Documentation From Knowledge Base
- operationId: `get_documentation_from_knowledge_base`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib), `agent_id` (query, opsional)
- Respons: 200, 422

### `PATCH /v1/convai/knowledge-base/{documentation_id}`
- Ringkasan: Update Document
- operationId: `update_document_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/{documentation_id}/chunk/{chunk_id}`
- Ringkasan: Get Documentation Chunk From Knowledge Base
- operationId: `get_documentation_chunk_from_knowledge_base`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib), `chunk_id` (path, wajib), `embedding_model` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/{documentation_id}/chunking-override`
- Ringkasan: Get Chunking Override
- operationId: `get_chunking_override_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/knowledge-base/{documentation_id}/chunking-override`
- Ringkasan: Update Chunking Override
- operationId: `update_chunking_override_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/{documentation_id}/chunks`
- Ringkasan: Get All Rag Chunks For A Document
- operationId: `get_documentation_chunks_from_knowledge_base`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib), `embedding_model` (query, wajib), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/{documentation_id}/content`
- Ringkasan: Get Document Content
- operationId: `get_knowledge_base_content`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/{documentation_id}/dependent-agents`
- Ringkasan: Get Dependent Agents List
- operationId: `get_knowledge_base_dependent_agents`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib), `dependent_type` (query, opsional), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/{documentation_id}/rag-index`
- Ringkasan: Get Rag Indexes Of The Specified Knowledgebase Document.
- operationId: `get_rag_indexes`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/{documentation_id}/rag-index`
- Ringkasan: Compute Rag Index.
- operationId: `rag_index_status`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/knowledge-base/{documentation_id}/rag-index/{rag_index_id}`
- Ringkasan: Delete Rag Index.
- operationId: `delete_rag_index`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib), `rag_index_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/{documentation_id}/refresh`
- Ringkasan: Refresh Url Document Content
- operationId: `refresh_url_document_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/{documentation_id}/source-file-url`
- Ringkasan: Get Document Source File Url
- operationId: `get_knowledge_base_source_file_url`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/knowledge-base/{documentation_id}/update-file`
- Ringkasan: Update File Document
- operationId: `update_file_document_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `documentation_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/convai/llm-usage/calculate`
- Ringkasan: Calculate Expected Llm Usage
- operationId: `get_public_llm_expected_cost_calculation`
- Auth (spec): — (tidak dideklarasikan)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/llm/list`
- Ringkasan: List Available Llms
- operationId: `list_available_llms`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `GET /v1/convai/mcp-servers`
- Ringkasan: List Mcp Servers
- operationId: `list_mcp_servers_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/convai/mcp-servers`
- Ringkasan: Create Mcp Server
- operationId: `create_mcp_server_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/mcp-servers/{mcp_server_id}`
- Ringkasan: Delete Mcp Server
- operationId: `delete_mcp_server_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/mcp-servers/{mcp_server_id}`
- Ringkasan: Get Mcp Server
- operationId: `get_mcp_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/mcp-servers/{mcp_server_id}`
- Ringkasan: Update Mcp Server Configuration
- operationId: `update_mcp_server_config_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `PATCH /v1/convai/mcp-servers/{mcp_server_id}/approval-policy`
- Ringkasan: Update Mcp Server Approval Policy
- operationId: `update_mcp_server_approval_policy_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/mcp-servers/{mcp_server_id}/tool-approvals`
- Ringkasan: Create Mcp Server Tool Approval
- operationId: `add_mcp_server_tool_approval_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/mcp-servers/{mcp_server_id}/tool-approvals/{tool_name}`
- Ringkasan: Delete Mcp Server Tool Approval
- operationId: `remove_mcp_server_tool_approval_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib), `tool_name` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/mcp-servers/{mcp_server_id}/tool-configs`
- Ringkasan: Create Mcp Tool Configuration Override
- operationId: `add_mcp_tool_config_override_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib), `environment` (query, opsional)
- Request body: application/json
- Respons: 200, 409, 422

### `DELETE /v1/convai/mcp-servers/{mcp_server_id}/tool-configs/{tool_name}`
- Ringkasan: Delete Mcp Tool Configuration Override
- operationId: `remove_mcp_tool_config_override_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib), `tool_name` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/mcp-servers/{mcp_server_id}/tool-configs/{tool_name}`
- Ringkasan: Get Mcp Tool Configuration Override
- operationId: `get_mcp_tool_config_override_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib), `tool_name` (path, wajib)
- Respons: 200, 404, 422

### `PATCH /v1/convai/mcp-servers/{mcp_server_id}/tool-configs/{tool_name}`
- Ringkasan: Update Mcp Tool Configuration Override
- operationId: `update_mcp_tool_config_override_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib), `tool_name` (path, wajib), `environment` (query, opsional)
- Request body: application/json
- Respons: 200, 404, 422

### `GET /v1/convai/mcp-servers/{mcp_server_id}/tools`
- Ringkasan: List Mcp Server Tools
- operationId: `list_mcp_server_tools_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `mcp_server_id` (path, wajib), `environment` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/attention`
- Ringkasan: List Outbound Campaign Attention Items
- operationId: `list_attention`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (query, opsional), `include_resolved` (query, opsional), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/outbound-campaigns/attention/{attention_id}/resolve`
- Ringkasan: Resolve An Outbound Campaign Attention Item
- operationId: `resolve_attention`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `attention_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/outbound-campaigns/attention/{attention_id}/retry`
- Ringkasan: Retry An Outbound Campaign Attention Item
- operationId: `retry_attention`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `attention_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/campaigns`
- Ringkasan: List Outbound Campaigns
- operationId: `list_campaigns`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `status` (query, opsional), `agent_id` (query, opsional), `channel` (query, opsional), `mode` (query, opsional), `search` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/outbound-campaigns/campaigns/pause-all`
- Ringkasan: Pause All Outbound Campaigns
- operationId: `pause_all_campaigns`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/convai/outbound-campaigns/campaigns/stop-all`
- Ringkasan: Stop All Outbound Campaigns
- operationId: `stop_all_campaigns`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/convai/outbound-campaigns/campaigns/submit`
- Ringkasan: Create An Outbound Campaign
- operationId: `submit_campaign`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/campaigns/{campaign_id}`
- Ringkasan: Get An Outbound Campaign
- operationId: `get_campaign`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/campaigns/{campaign_id}/calls`
- Ringkasan: List Outbound Campaign Calls
- operationId: `list_campaign_calls`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib), `page_size` (query, opsional), `lead_id` (query, opsional), `status` (query, opsional), `call_result` (query, opsional), `stage` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/campaigns/{campaign_id}/export`
- Ringkasan: Export Outbound Campaign Calls
- operationId: `export_campaign`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib), `limit` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/campaigns/{campaign_id}/follow-up-requests`
- Ringkasan: Get Outbound Campaign Follow-Up Requests
- operationId: `get_campaign_follow_up_requests`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/campaigns/{campaign_id}/leads`
- Ringkasan: List Outbound Campaign Leads
- operationId: `list_campaign_leads`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib), `page_size` (query, opsional), `search` (query, opsional), `status` (query, opsional), `disposition` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/outbound-campaigns/campaigns/{campaign_id}/leads`
- Ringkasan: Add Leads To An Outbound Campaign
- operationId: `add_campaign_leads`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/outbound-campaigns/campaigns/{campaign_id}/leads/{lead_id}`
- Ringkasan: Remove An Outbound Campaign Lead
- operationId: `suppress_lead`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib), `lead_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/campaigns/{campaign_id}/leads/{lead_id}`
- Ringkasan: Get An Outbound Campaign Lead
- operationId: `get_campaign_lead`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib), `lead_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/outbound-campaigns/campaigns/{campaign_id}/pause`
- Ringkasan: Pause An Outbound Campaign
- operationId: `pause_campaign`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/campaigns/{campaign_id}/progress`
- Ringkasan: Get Outbound Campaign Progress
- operationId: `get_campaign_progress`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/outbound-campaigns/campaigns/{campaign_id}/resume`
- Ringkasan: Resume An Outbound Campaign
- operationId: `resume_campaign`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/outbound-campaigns/campaigns/{campaign_id}/stop`
- Ringkasan: Stop An Outbound Campaign
- operationId: `stop_campaign`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `campaign_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/outbound-campaigns/config`
- Ringkasan: Get Outbound Campaign Configuration
- operationId: `get_workspace_config`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `PUT /v1/convai/outbound-campaigns/config`
- Ringkasan: Replace Outbound Campaign Configuration
- operationId: `replace_workspace_config`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/phone-numbers`
- Ringkasan: List Phone Numbers
- operationId: `list_phone_numbers_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `provider` (query, opsional), `agent_id` (query, opsional), `branch_id` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/phone-numbers`
- Ringkasan: Import Phone Number
- operationId: `create_phone_number_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/phone-numbers/{phone_number_id}`
- Ringkasan: Delete Phone Number
- operationId: `delete_phone_number_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `phone_number_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/phone-numbers/{phone_number_id}`
- Ringkasan: Get Phone Number
- operationId: `get_phone_number_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `phone_number_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/phone-numbers/{phone_number_id}`
- Ringkasan: Update Phone Number
- operationId: `update_phone_number_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `phone_number_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/phone-numbers/{phone_number_id}/sip-messages`
- Ringkasan: Get Sip Messages For A Phone Number
- operationId: `list_sip_messages`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `phone_number_id` (path, wajib), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/secrets`
- Ringkasan: Get Convai Workspace Secrets
- operationId: `get_secrets_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `dependency_limit` (query, opsional), `search` (query, opsional), `include_dependencies` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/secrets`
- Ringkasan: Create Convai Workspace Secret
- operationId: `create_secret_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/secrets/{secret_id}`
- Ringkasan: Delete Convai Workspace Secret
- operationId: `delete_secret_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `secret_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/convai/secrets/{secret_id}`
- Ringkasan: Get Convai Workspace Secret
- operationId: `get_secret_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `secret_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/secrets/{secret_id}`
- Ringkasan: Update Convai Workspace Secret
- operationId: `update_secret_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `secret_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/secrets/{secret_id}/dependencies/{resource_type}`
- Ringkasan: Get Secret Dependencies By Type
- operationId: `get_secret_dependencies_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `secret_id` (path, wajib), `resource_type` (path, wajib), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/settings`
- Ringkasan: Get Convai Settings
- operationId: `get_settings_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `PATCH /v1/convai/settings`
- Ringkasan: Update Convai Settings
- operationId: `update_settings_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/settings/dashboard`
- Ringkasan: Get Convai Dashboard Settings
- operationId: `get_dashboard_settings_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `PATCH /v1/convai/settings/dashboard`
- Ringkasan: Update Convai Dashboard Settings
- operationId: `update_dashboard_settings_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/sip-trunk/outbound-call`
- Ringkasan: Handle An Outbound Call Via Sip Trunk
- operationId: `handle_sip_trunk_outbound_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/tags`
- Ringkasan: List Conversation Tags
- operationId: `list_conversation_tags_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/tags`
- Ringkasan: Create Conversation Tag
- operationId: `create_conversation_tag_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/tags/{tag_id}`
- Ringkasan: Delete Conversation Tag
- operationId: `delete_conversation_tag_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `tag_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/convai/tags/{tag_id}`
- Ringkasan: Get Conversation Tag
- operationId: `get_conversation_tag_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `tag_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/tags/{tag_id}`
- Ringkasan: Update Conversation Tag
- operationId: `update_conversation_tag_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `tag_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/tools`
- Ringkasan: Get Tools
- operationId: `get_tools_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `search` (query, opsional), `page_size` (query, opsional), `show_only_owned_documents` (query, opsional), `created_by_user_id` (query, opsional), `types` (query, opsional), `sort_direction` (query, opsional), `sort_by` (query, opsional), `used_by_agent_id` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/tools`
- Ringkasan: Add Tool
- operationId: `add_tool_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/tools/{tool_id}`
- Ringkasan: Delete Tool
- operationId: `delete_tool_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `tool_id` (path, wajib), `force` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/tools/{tool_id}`
- Ringkasan: Get Tool
- operationId: `get_tool_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `tool_id` (path, wajib), `environment` (query, opsional)
- Respons: 200, 422

### `PATCH /v1/convai/tools/{tool_id}`
- Ringkasan: Update Tool
- operationId: `update_tool_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `tool_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/tools/{tool_id}/dependent-agents`
- Ringkasan: Get Dependent Agents List
- operationId: `get_tool_dependent_agents_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `tool_id` (path, wajib), `cursor` (query, opsional), `page_size` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/tools/{tool_id}/executions`
- Ringkasan: Get Tool Executions
- operationId: `get_tool_executions_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `tool_id` (path, wajib), `cursor` (query, opsional), `page_size` (query, opsional), `is_error` (query, opsional), `agent_id` (query, opsional), `branch_id` (query, opsional), `start_time` (query, opsional), `end_time` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/twilio/outbound-call`
- Ringkasan: Handle An Outbound Call Via Twilio
- operationId: `handle_twilio_outbound_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/twilio/register-call`
- Ringkasan: Register A Twilio Call And Return Twiml
- operationId: `register_twilio_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/users`
- Ringkasan: Get Conversation Users
- operationId: `get_conversation_users_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (query, opsional), `branch_id` (query, opsional), `call_start_before_unix` (query, opsional), `call_start_after_unix` (query, opsional), `search` (query, opsional), `page_size` (query, opsional), `sort_by` (query, opsional), `sort_direction` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/users/find-by-identity`
- Ringkasan: Find Agents User By Identity
- operationId: `find_agents_user_by_identity_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/v2/phone-numbers`
- Ringkasan: List Phone Numbers Page
- operationId: `list_phone_numbers_page_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `search` (query, opsional), `label` (query, opsional), `phone_number` (query, opsional), `provider` (query, opsional), `supports_outbound` (query, opsional), `agent_id` (query, opsional), `branch_id` (query, opsional), `sort_by` (query, opsional), `sort_direction` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/whatsapp-accounts`
- Ringkasan: List Whatsapp Accounts
- operationId: `list_whatsapp_accounts`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (query, opsional)
- Respons: 200, 422

### `DELETE /v1/convai/whatsapp-accounts/{phone_number_id}`
- Ringkasan: Delete Whatsapp Account
- operationId: `delete_whatsapp_account`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `phone_number_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/whatsapp-accounts/{phone_number_id}`
- Ringkasan: Get Whatsapp Account
- operationId: `get_whatsapp_account`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `phone_number_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/whatsapp-accounts/{phone_number_id}`
- Ringkasan: Update Whatsapp Account
- operationId: `update_whatsapp_account`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `phone_number_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/whatsapp/outbound-call`
- Ringkasan: Make An Outbound Call Via Whatsapp
- operationId: `whatsapp_outbound_call`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/whatsapp/outbound-message`
- Ringkasan: Send An Outbound Message Via Whatsapp
- operationId: `whatsapp_outbound_message`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422


## smb (86)

### `GET /v1/reception/agent-info`
- Ringkasan: Get Business Profile
- operationId: `smb_get_agent_info`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/agent-info`
- Ringkasan: Update Business Profile
- operationId: `smb_update_agent_info`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/assets`
- Ringkasan: Get All Assets
- operationId: `smb_list_assets`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/assets`
- Ringkasan: Create Asset
- operationId: `smb_create_asset`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/assets/{asset_id}`
- Ringkasan: Delete Asset
- operationId: `smb_delete_asset`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `asset_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `GET /v1/reception/assets/{asset_id}`
- Ringkasan: Get Asset
- operationId: `smb_get_asset`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `asset_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/assets/{asset_id}`
- Ringkasan: Update Asset
- operationId: `smb_update_asset`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `asset_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/customer-facing-agents`
- Ringkasan: List Receptionists
- operationId: `smb_list_customer_facing_agents`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PATCH /v1/reception/customer-facing-agents/{agent_id}`
- Ringkasan: Update Receptionist
- operationId: `smb_update_customer_facing_agent`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/customer-facing-agents/{agent_id}/activate`
- Ringkasan: Activate Receptionist
- operationId: `smb_activate_customer_facing_agent`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `GET /v1/reception/customer-facing-agents/{agent_id}/procedures`
- Ringkasan: List Procedures
- operationId: `smb_list_agent_procedures`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/customer-facing-agents/{agent_id}/procedures`
- Ringkasan: Add Procedure
- operationId: `smb_add_agent_procedure`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 201, 422

### `DELETE /v1/reception/customer-facing-agents/{agent_id}/procedures/{procedure_id}`
- Ringkasan: Delete Procedure
- operationId: `smb_delete_agent_procedure`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `procedure_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/customer-facing-agents/{agent_id}/procedures/{procedure_id}`
- Ringkasan: Update Procedure
- operationId: `smb_update_agent_procedure`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `procedure_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/customer-facing-agents/{agent_id}/rules`
- Ringkasan: Add Rule
- operationId: `smb_add_agent_rule`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/customer-facing-agents/{agent_id}/rules/{rule_id}`
- Ringkasan: Delete Rule
- operationId: `smb_delete_agent_rule`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `rule_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/customer-facing-agents/{agent_id}/rules/{rule_id}`
- Ringkasan: Update Rule
- operationId: `smb_update_agent_rule`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `rule_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/customer-facing-agents/{agent_id}/transfer-rules`
- Ringkasan: Add Transfer Rule
- operationId: `smb_add_transfer_rule`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/customer-facing-agents/{agent_id}/transfer-rules/{rule_id}`
- Ringkasan: Delete Transfer Rule
- operationId: `smb_delete_transfer_rule`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `rule_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/customer-facing-agents/{agent_id}/transfer-rules/{rule_id}`
- Ringkasan: Update Transfer Rule
- operationId: `smb_update_transfer_rule`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `rule_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/holidays`
- Ringkasan: Get All Holidays
- operationId: `smb_list_holidays`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `start_unix` (query, opsional), `end_unix` (query, opsional), `time_off_type` (query, opsional), `resource_id` (query, opsional), `location_id` (query, opsional), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/holidays`
- Ringkasan: Create Holiday
- operationId: `smb_create_holiday`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/holidays/{holiday_id}`
- Ringkasan: Delete Holiday
- operationId: `smb_delete_holiday`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `holiday_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `GET /v1/reception/holidays/{holiday_id}`
- Ringkasan: Get Holiday
- operationId: `smb_get_holiday`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `holiday_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/holidays/{holiday_id}`
- Ringkasan: Update Holiday
- operationId: `smb_update_holiday`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `holiday_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/knowledge-sources`
- Ringkasan: List Knowledge Sources
- operationId: `smb_list_knowledge_sources`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/knowledge-sources`
- Ringkasan: Upload Knowledge Source
- operationId: `smb_upload_knowledge_source`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/reception/knowledge-sources/urls`
- Ringkasan: Add Url Source
- operationId: `smb_add_url_source`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/knowledge-sources/{source_id}`
- Ringkasan: Delete Knowledge Source
- operationId: `smb_delete_knowledge_source`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `source_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `GET /v1/reception/knowledge-sources/{source_id}`
- Ringkasan: Get Knowledge Source
- operationId: `smb_get_knowledge_source`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `source_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `GET /v1/reception/locations`
- Ringkasan: List Locations
- operationId: `smb_list_locations`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/locations`
- Ringkasan: Create Location
- operationId: `smb_create_location`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/locations/{location_id}`
- Ringkasan: Delete Location
- operationId: `smb_delete_location`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `location_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `GET /v1/reception/locations/{location_id}`
- Ringkasan: Get Location
- operationId: `smb_get_location`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `location_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/locations/{location_id}`
- Ringkasan: Update Location
- operationId: `smb_update_location`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `location_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/phone-numbers/assignments`
- Ringkasan: List Phone Numbers
- operationId: `smb_list_workspace_phone_assignments`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/phone-numbers/assignments`
- Ringkasan: Assign Phone Number
- operationId: `smb_assign_phone_number`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 201, 422

### `DELETE /v1/reception/phone-numbers/assignments/{phone_assignment_id}`
- Ringkasan: Release Phone Number
- operationId: `smb_release_phone_assignment`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `phone_assignment_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 204, 422

### `PATCH /v1/reception/phone-numbers/assignments/{phone_assignment_id}`
- Ringkasan: Move Phone Number
- operationId: `smb_reassign_phone_to_agent`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `phone_assignment_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/products`
- Ringkasan: Get All Products
- operationId: `smb_list_products`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `group` (query, opsional), `is_active` (query, opsional), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/products`
- Ringkasan: Create Product
- operationId: `smb_create_product`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/products/{product_id}`
- Ringkasan: Delete Product
- operationId: `smb_delete_product`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `product_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `GET /v1/reception/products/{product_id}`
- Ringkasan: Get Product
- operationId: `smb_get_product`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `product_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/products/{product_id}`
- Ringkasan: Update Product
- operationId: `smb_update_product`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `product_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `PATCH /v1/reception/products/{product_id}/stock`
- Ringkasan: Update Product Stock
- operationId: `smb_update_product_stock`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `product_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/products/{product_id}/stock/adjust`
- Ringkasan: Adjust Product Stock
- operationId: `smb_adjust_product_stock`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `product_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/pronunciation-rules`
- Ringkasan: Get Pronunciation Rules
- operationId: `smb_get_pronunciation_rules`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/pronunciation-rules`
- Ringkasan: Set Pronunciation Rules
- operationId: `smb_set_pronunciation_rules`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/reseller/billing/invoices`
- Ringkasan: List Reseller Invoices
- operationId: `smb_list_reseller_invoices`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional)
- Respons: 200, 422

### `GET /v1/reception/reseller/billing/invoices/{invoice_id}`
- Ringkasan: Get Reseller Invoice
- operationId: `smb_get_reseller_invoice`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `invoice_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/reception/reseller/billing/upcoming`
- Ringkasan: List Reseller Upcoming Payments
- operationId: `smb_list_reseller_upcoming_payments`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `GET /v1/reception/reseller/bulk-operations`
- Ringkasan: List Reseller Bulk Operations
- operationId: `smb_reseller_list_bulk_operations`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional)
- Respons: 200, 422

### `POST /v1/reception/reseller/bulk-operations`
- Ringkasan: Create Reseller Bulk Operation
- operationId: `smb_reseller_create_bulk_operation`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 202, 422

### `GET /v1/reception/reseller/bulk-operations/{batch_id}`
- Ringkasan: Get Reseller Bulk Operation
- operationId: `smb_reseller_get_bulk_operation`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `batch_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/reception/reseller/tier-ladder`
- Ringkasan: List Reseller Tiers
- operationId: `smb_list_reseller_tier_ladder`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `GET /v1/reception/reseller/workspaces`
- Ringkasan: List Reseller Workspaces
- operationId: `smb_list_reseller_workspaces`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `search` (query, opsional), `sort` (query, opsional)
- Respons: 200, 422

### `POST /v1/reception/reseller/workspaces`
- Ringkasan: Create Reseller Workspace
- operationId: `smb_reseller_provision_workspace`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `PATCH /v1/reception/reseller/workspaces/{workspace_id}`
- Ringkasan: Update Reseller Workspace
- operationId: `smb_reseller_update_workspace`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/reseller/workspaces/{workspace_id}/complete-onboarding`
- Ringkasan: Complete Reseller Workspace Onboarding
- operationId: `smb_reseller_complete_workspace_onboarding`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Respons: 200, 422

### `DELETE /v1/reception/reseller/workspaces/{workspace_id}/subscription`
- Ringkasan: Unassign Reseller Tier
- operationId: `smb_unassign_reseller_tier`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/reception/reseller/workspaces/{workspace_id}/subscription`
- Ringkasan: Change Reseller Tier
- operationId: `smb_change_reseller_tier`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/reseller/workspaces/{workspace_id}/subscription`
- Ringkasan: Assign Reseller Tier
- operationId: `smb_assign_reseller_tier`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/reseller/workspaces/{workspace_id}/subscription/cancel-downgrade`
- Ringkasan: Cancel Reseller Pending Downgrade
- operationId: `smb_cancel_reseller_pending_downgrade`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/reception/reseller/workspaces/{workspace_id}/subscription/restore`
- Ringkasan: Restore Reseller Subscription
- operationId: `smb_restore_reseller_subscription`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/reception/reseller/workspaces/{workspace_id}/team`
- Ringkasan: Get Reseller Workspace Team
- operationId: `smb_reseller_get_workspace_team`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/reception/reseller/workspaces/{workspace_id}/team/invites`
- Ringkasan: Invite Reseller Workspace Member
- operationId: `smb_reseller_invite_workspace_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/reseller/workspaces/{workspace_id}/team/invites/resend`
- Ringkasan: Resend Reseller Workspace Invite
- operationId: `smb_reseller_resend_workspace_invite`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/reseller/workspaces/{workspace_id}/team/invites/revoke`
- Ringkasan: Revoke Reseller Workspace Invite
- operationId: `smb_reseller_revoke_workspace_invite`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/reseller/workspaces/{workspace_id}/team/members/{user_id}`
- Ringkasan: Remove Reseller Workspace Member
- operationId: `smb_reseller_remove_workspace_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `workspace_id` (path, wajib), `user_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/reception/services`
- Ringkasan: Get All Services
- operationId: `smb_list_services`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `staff_id` (query, opsional), `asset_id` (query, opsional), `is_active` (query, opsional), `kind` (query, opsional), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/services`
- Ringkasan: Create Service
- operationId: `smb_create_service`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/services/{service_id}`
- Ringkasan: Delete Service
- operationId: `smb_delete_service`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `service_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `GET /v1/reception/services/{service_id}`
- Ringkasan: Get Service
- operationId: `smb_get_service`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `service_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/services/{service_id}`
- Ringkasan: Update Service
- operationId: `smb_update_service`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `service_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/reception/services/{service_id}/confirm-update`
- Ringkasan: Confirm Service Update
- operationId: `smb_confirm_service_update`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `service_id` (path, wajib), `reprice` (query, opsional), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/staff`
- Ringkasan: Get All Staff
- operationId: `smb_list_staff`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/staff`
- Ringkasan: Create Staff Member
- operationId: `smb_create_staff_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/staff/{staff_id}`
- Ringkasan: Delete Staff Member
- operationId: `smb_delete_staff_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `staff_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `GET /v1/reception/staff/{staff_id}`
- Ringkasan: Get Staff Member
- operationId: `smb_get_staff_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `staff_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PUT /v1/reception/staff/{staff_id}`
- Ringkasan: Update Staff Member
- operationId: `smb_update_staff_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `staff_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/reception/team/invites`
- Ringkasan: Cancel Team Invite
- operationId: `smb_cancel_team_invite`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/team/invites`
- Ringkasan: Get Pending Team Invites
- operationId: `smb_list_team_invites`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `POST /v1/reception/team/invites`
- Ringkasan: Invite Team Member
- operationId: `smb_invite_team_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/reception/team/members`
- Ringkasan: Get Team Members
- operationId: `smb_list_team_members`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `DELETE /v1/reception/team/members/{user_id}`
- Ringkasan: Remove Team Member
- operationId: `smb_remove_team_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `user_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Respons: 200, 422

### `PATCH /v1/reception/team/members/{user_id}`
- Ringkasan: Update Team Member Role
- operationId: `smb_update_team_member_role`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `user_id` (path, wajib), `xi-workspace-id` (header, wajib)
- Request body: application/json
- Respons: 200, 422


## workspace (33)

### `GET /v1/service-accounts`
- Ringkasan: Get Workspace Service Accounts
- operationId: `get_workspace_service_accounts`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/service-accounts`
- Ringkasan: Create Service Account
- operationId: `create_service_account`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/service-accounts/{service_account_user_id}/api-keys`
- Ringkasan: Get Service Account Api Keys Route
- operationId: `get_service_account_api_keys_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `service_account_user_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/service-accounts/{service_account_user_id}/api-keys`
- Ringkasan: Create Service Account Api Key
- operationId: `create_service_account_api_key`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `service_account_user_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/service-accounts/{service_account_user_id}/api-keys/{api_key_id}`
- Ringkasan: Delete Service Account Api Key
- operationId: `delete_service_account_api_key`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `service_account_user_id` (path, wajib), `api_key_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/service-accounts/{service_account_user_id}/api-keys/{api_key_id}`
- Ringkasan: Edit Service Account Api Key
- operationId: `edit_service_account_api_key`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `service_account_user_id` (path, wajib), `api_key_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/service-accounts/{service_account_user_id}/api-keys/{api_key_id}/disable`
- Ringkasan: Disable Service Account Api Key
- operationId: `disable_service_account_api_key`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `service_account_user_id` (path, wajib), `api_key_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/workspace/audit-logs`
- Ringkasan: Get Workspace Audit Logs
- operationId: `get_workspace_audit_logs`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `limit` (query, opsional), `cursor` (query, opsional), `time_from_unix_ms` (query, opsional), `time_to_unix_ms` (query, opsional), `actor_uid` (query, opsional), `class_name` (query, opsional), `activity_name` (query, opsional)
- Respons: 200, 422

### `GET /v1/workspace/auth-connections`
- Ringkasan: Get Workspace Auth Connections
- operationId: `list_auth_connections`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/workspace/auth-connections`
- Ringkasan: Create Workspace Auth Connection
- operationId: `create_auth_connection`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/workspace/auth-connections/{auth_connection_id}`
- Ringkasan: Delete Workspace Auth Connection
- operationId: `delete_auth_connection`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `auth_connection_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/workspace/auth-connections/{auth_connection_id}`
- Ringkasan: Update Workspace Auth Connection
- operationId: `update_auth_connection`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `auth_connection_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/workspace/groups`
- Ringkasan: Get All Groups
- operationId: `get_groups_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `GET /v1/workspace/groups/search`
- Ringkasan: Search User Groups
- operationId: `search_groups`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `name` (query, wajib)
- Respons: 200, 422

### `POST /v1/workspace/groups/{group_id}/members`
- Ringkasan: Add Member To User Group
- operationId: `add_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `group_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/workspace/groups/{group_id}/members/remove`
- Ringkasan: Delete Member From User Group
- operationId: `remove_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `group_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `PUT /v1/workspace/groups/{group_id}/usage-limit`
- Ringkasan: Update Billing Group Usage Limit
- operationId: `update_workspace_group_usage_limit`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `group_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/workspace/invites`
- Ringkasan: Delete Existing Invitation
- operationId: `delete_invite`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/workspace/invites/add`
- Ringkasan: Invite User
- operationId: `invite_user`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/workspace/invites/add-bulk`
- Ringkasan: Invite Multiple Users
- operationId: `invite_users_bulk`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/workspace/members`
- Ringkasan: Get Workspace Members
- operationId: `get_workspace_members`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/workspace/members`
- Ringkasan: Update Member
- operationId: `update_workspace_member`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/workspace/members/{user_id}/usage-limit`
- Ringkasan: Get Member Usage Limit
- operationId: `get_workspace_member_usage_limit`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `user_id` (path, wajib)
- Respons: 200, 422

### `PUT /v1/workspace/members/{user_id}/usage-limit`
- Ringkasan: Update Member Usage Limit
- operationId: `update_workspace_member_usage_limit`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `user_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/workspace/resources/{resource_id}`
- Ringkasan: Get Resource
- operationId: `get_resource_metadata`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `resource_id` (path, wajib), `resource_type` (query, wajib)
- Respons: 200, 422

### `POST /v1/workspace/resources/{resource_id}/share`
- Ringkasan: Share Workspace Resource
- operationId: `share_resource_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `resource_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/workspace/resources/{resource_id}/unshare`
- Ringkasan: Unshare Workspace Resource
- operationId: `unshare_resource_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `resource_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/workspace/webhooks`
- Ringkasan: List Workspace Webhooks
- operationId: `get_workspace_webhooks_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `include_usages` (query, opsional)
- Respons: 200, 422

### `POST /v1/workspace/webhooks`
- Ringkasan: Create Workspace Webhook
- operationId: `create_workspace_webhook_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/workspace/webhooks/{webhook_id}`
- Ringkasan: Delete Workspace Webhook
- operationId: `delete_workspace_webhook_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `webhook_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/workspace/webhooks/{webhook_id}`
- Ringkasan: Update Workspace Webhook
- operationId: `edit_workspace_webhook_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `webhook_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/workspaces/api-keys/disable`
- Ringkasan: Disable Api Key
- operationId: `disable`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `api_key_name` (query, wajib)
- Respons: 200, 422

### `POST /v1/workspaces/api-keys/third-party-disabling`
- Ringkasan: Set Workspace Third-Party Disabling Policy
- operationId: `set_third_party_disabling_policy`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422


## (untagged) (29)

### `GET /docs`
- Ringkasan: Redirect To Mintlify
- operationId: `redirect_to_mintlify`
- Auth (spec): — (tidak dideklarasikan)
- Respons: 200

### `GET /v1/convai/agent-testing`
- Ringkasan: List Agent Response Tests
- operationId: `list_chat_response_tests_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `search` (query, opsional), `parent_folder_id` (query, opsional), `types` (query, opsional), `include_folders` (query, opsional), `sort_mode` (query, opsional), `sharing_mode` (query, opsional), `created_by_user_id` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/agent-testing/create`
- Ringkasan: Create Agent Response Test
- operationId: `create_agent_response_test_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agent-testing/summaries`
- Ringkasan: Get Agent Response Test Summaries By Ids
- operationId: `get_agent_response_tests_summaries_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/agent-testing/{test_id}`
- Ringkasan: Delete Agent Response Test
- operationId: `delete_chat_response_test_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `test_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/agent-testing/{test_id}`
- Ringkasan: Get Agent Response Test By Id
- operationId: `get_agent_response_test_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `test_id` (path, wajib)
- Respons: 200, 422

### `PUT /v1/convai/agent-testing/{test_id}`
- Ringkasan: Update Agent Response Test
- operationId: `update_agent_response_test_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `test_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/run-tests`
- Ringkasan: Run Tests On The Agent
- operationId: `run_agent_test_suite_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/triage-tickets`
- Ringkasan: List Agent Conversation Tickets
- operationId: `list_agent_conversation_tickets_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `page_size` (query, opsional), `conversation_id` (query, opsional), `status` (query, opsional), `sources` (query, opsional), `priorities` (query, opsional), `sort_by` (query, opsional), `owner_user_id` (query, opsional), `assignee_user_id` (query, opsional), `label` (query, opsional), `merged_into_ticket_id` (query, opsional), `search` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/agents/{agent_id}/triage-tickets`
- Ringkasan: Create Manual Agent Ticket
- operationId: `create_manual_agent_ticket_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/agents/{agent_id}/triage-tickets/assignable-users`
- Ringkasan: Get Agent Conversation Ticket Assignable Users
- operationId: `get_assignable_users_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/test-invocations`
- Ringkasan: List Test Invocations
- operationId: `list_test_invocations_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (query, opsional), `branch_id` (query, opsional), `created_by_user_id` (query, opsional), `test_id` (query, opsional), `start_time` (query, opsional), `end_time` (query, opsional), `version_id` (query, opsional), `page_size` (query, opsional), `search` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `GET /v1/convai/test-invocations/{test_invocation_id}`
- Ringkasan: Get Test Invocation
- operationId: `get_test_invocation_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `test_invocation_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/test-invocations/{test_invocation_id}`
- Ringkasan: Update Test Invocation
- operationId: `update_test_invocation_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `test_invocation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/test-invocations/{test_invocation_id}/cancel`
- Ringkasan: Cancel Test Invocation
- operationId: `cancel_test_invocation_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `test_invocation_id` (path, wajib)
- Respons: 204, 422

### `POST /v1/convai/test-invocations/{test_invocation_id}/resubmit`
- Ringkasan: Resubmit Tests
- operationId: `resubmit_tests_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `test_invocation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/triage-tickets`
- Ringkasan: List Workspace Conversation Tickets
- operationId: `list_workspace_conversation_tickets_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `agent_id` (query, opsional), `conversation_id` (query, opsional), `status` (query, opsional), `sources` (query, opsional), `priorities` (query, opsional), `sort_by` (query, opsional), `owner_user_id` (query, opsional), `assignee_user_id` (query, opsional), `label` (query, opsional), `merged_into_ticket_id` (query, opsional), `search` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/triage-tickets`
- Ringkasan: Create Agent Conversation Ticket
- operationId: `create_agent_conversation_ticket_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/triage-tickets/{agentqa_ticket_id}`
- Ringkasan: Delete Agent Conversation Ticket
- operationId: `delete_agent_conversation_ticket_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agentqa_ticket_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/convai/triage-tickets/{agentqa_ticket_id}`
- Ringkasan: Get Agent Conversation Ticket
- operationId: `get_agent_conversation_ticket_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agentqa_ticket_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/triage-tickets/{agentqa_ticket_id}`
- Ringkasan: Update Agent Conversation Ticket
- operationId: `update_agent_conversation_ticket_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agentqa_ticket_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/triage-tickets/{agentqa_ticket_id}/comments`
- Ringkasan: Add Comment To Agent Conversation Ticket
- operationId: `add_ticket_comment_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agentqa_ticket_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/triage-tickets/{agentqa_ticket_id}/merge`
- Ringkasan: Merge Agent Conversation Tickets
- operationId: `merge_agent_conversation_tickets_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agentqa_ticket_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/triage-tickets/{agentqa_ticket_id}/turn-comments`
- Ringkasan: Add Turn Comment To Agent Conversation Ticket
- operationId: `add_turn_comment_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agentqa_ticket_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/usage/character-stats`
- Ringkasan: Get Characters Usage Metrics (Deprecated)
- operationId: `usage_characters`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `start_unix` (query, wajib), `end_unix` (query, wajib), `include_workspace_metrics` (query, opsional), `breakdown_type` (query, opsional), `aggregation_interval` (query, opsional), `aggregation_bucket_size` (query, opsional), `metric` (query, opsional)
- Respons: 200, 422

### `GET /v1/user`
- Ringkasan: Get User Info
- operationId: `get_user_info`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `GET /v1/user/subscription`
- Ringkasan: Get User Subscription Info
- operationId: `get_user_subscription_info`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/workspace/webhooks/{webhook_id}/deliveries/{delivery_id}/redeliver`
- Ringkasan: Redeliver Webhook Delivery
- operationId: `redeliver_webhook_delivery_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `webhook_id` (path, wajib), `delivery_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/workspace/webhooks/{webhook_id}/test`
- Ringkasan: Send Test Webhook Event
- operationId: `send_test_webhook_event_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `webhook_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422


## studio (23)

### `POST /v1/studio/podcasts`
- Ringkasan: Create Podcast
- operationId: `create_podcast`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `safety-identifier` (header, opsional)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/studio/projects`
- Ringkasan: List Studio Projects
- operationId: `get_projects`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/studio/projects`
- Ringkasan: Create Studio Project
- operationId: `add_project`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422

### `DELETE /v1/studio/projects/{project_id}`
- Ringkasan: Delete Studio Project
- operationId: `delete_project`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/studio/projects/{project_id}`
- Ringkasan: Get Studio Project
- operationId: `get_project_by_id`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `share_id` (query, opsional)
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}`
- Ringkasan: Update Studio Project
- operationId: `edit_project`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/studio/projects/{project_id}/chapters`
- Ringkasan: List Chapters
- operationId: `get_chapters`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}/chapters`
- Ringkasan: Create Chapter
- operationId: `add_chapter`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/studio/projects/{project_id}/chapters/{chapter_id}`
- Ringkasan: Delete Chapter
- operationId: `delete_chapter_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `chapter_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/studio/projects/{project_id}/chapters/{chapter_id}`
- Ringkasan: Get Chapter
- operationId: `get_chapter_by_id_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `chapter_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}/chapters/{chapter_id}`
- Ringkasan: Update Chapter
- operationId: `edit_chapter`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `chapter_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}/chapters/{chapter_id}/convert`
- Ringkasan: Convert Chapter
- operationId: `convert_chapter_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `chapter_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/studio/projects/{project_id}/chapters/{chapter_id}/snapshots`
- Ringkasan: List Chapter Snapshots
- operationId: `get_chapter_snapshots`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `chapter_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/studio/projects/{project_id}/chapters/{chapter_id}/snapshots/{chapter_snapshot_id}`
- Ringkasan: Get Chapter Snapshot
- operationId: `get_chapter_snapshot_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `chapter_id` (path, wajib), `chapter_snapshot_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}/chapters/{chapter_id}/snapshots/{chapter_snapshot_id}/stream`
- Ringkasan: Stream Chapter Audio
- operationId: `stream_chapter_snapshot_audio`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `chapter_id` (path, wajib), `chapter_snapshot_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}/content`
- Ringkasan: Update Studio Project Content
- operationId: `edit_project_content`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}/convert`
- Ringkasan: Convert Studio Project
- operationId: `convert_project_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/studio/projects/{project_id}/muted-tracks`
- Ringkasan: Get Project Muted Tracks
- operationId: `get_project_muted_tracks_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}/pronunciation-dictionaries`
- Ringkasan: Create Pronunciation Dictionaries
- operationId: `update_pronunciation_dictionaries`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/studio/projects/{project_id}/snapshots`
- Ringkasan: List Studio Project Snapshots
- operationId: `get_project_snapshots`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/studio/projects/{project_id}/snapshots/{project_snapshot_id}`
- Ringkasan: Get Project Snapshot
- operationId: `get_project_snapshot_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `project_snapshot_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}/snapshots/{project_snapshot_id}/archive`
- Ringkasan: Stream Archive With Studio Project Audio
- operationId: `stream_project_snapshot_archive_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `project_snapshot_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/studio/projects/{project_id}/snapshots/{project_snapshot_id}/stream`
- Ringkasan: Stream Studio Project Audio
- operationId: `stream_project_snapshot_audio_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `project_snapshot_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422


## voices (21)

### `GET /v1/shared-voices`
- Ringkasan: Get Voices
- operationId: `get_library_voices`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `category` (query, opsional), `gender` (query, opsional), `age` (query, opsional), `accent` (query, opsional), `language` (query, opsional), `locale` (query, opsional), `search` (query, opsional), `use_cases` (query, opsional), `descriptives` (query, opsional), `featured` (query, opsional), `min_notice_period_days` (query, opsional), `include_custom_rates` (query, opsional), `include_live_moderated` (query, opsional), `reader_app_enabled` (query, opsional), `owner_id` (query, opsional), `sort` (query, opsional), `page` (query, opsional)
- Respons: 200, 422

### `POST /v1/similar-voices`
- Ringkasan: Get Similar Library Voices
- operationId: `get_similar_library_voices`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `category` (query, opsional), `gender` (query, opsional), `age` (query, opsional), `use_cases` (query, opsional), `min_notice_period_days` (query, opsional), `include_custom_rates` (query, opsional), `include_live_moderated` (query, opsional), `owner_id` (query, opsional)
- Request body: multipart/form-data
- Respons: 200, 422

### `GET /v1/voices`
- Ringkasan: List Voices
- operationId: `get_voices`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `show_legacy` (query, opsional)
- Respons: 200, 422

### `GET /v1/voices/accents`
- Ringkasan: Get Voice Accents
- operationId: `get_voice_accents`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `language` (query, opsional), `model_id` (query, opsional)
- Respons: 200, 422

### `POST /v1/voices/add`
- Ringkasan: Add Voice
- operationId: `add_voice`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/voices/add/{public_user_id}/{voice_id}`
- Ringkasan: Add Shared Voice
- operationId: `add_sharing_voice`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `public_user_id` (path, wajib), `voice_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/voices/collections`
- Ringkasan: List Voice Collections
- operationId: `get_user_voice_collections`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422

### `POST /v1/voices/collections`
- Ringkasan: Create Voice Collection
- operationId: `create_or_update_user_voice_collection`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/voices/collections/{collection_id}`
- Ringkasan: Delete Voice Collection
- operationId: `delete_user_voice_collection`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `collection_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/voices/collections/{collection_id}`
- Ringkasan: Get Voice Collection
- operationId: `get_user_voice_collection`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `collection_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/voices/collections/{collection_id}`
- Ringkasan: Update Voice Collection
- operationId: `update_user_voice_collection`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `collection_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/voices/collections/{collection_id}/voice/{voice_id}`
- Ringkasan: Remove Voice From Collection
- operationId: `remove_voice_from_user_voice_collection`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `collection_id` (path, wajib), `voice_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/voices/collections/{collection_id}/voice/{voice_id}`
- Ringkasan: Add Voice To Collection
- operationId: `add_voice_to_user_voice_collection`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `collection_id` (path, wajib), `voice_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/voices/settings/default`
- Ringkasan: Get Default Voice Settings.
- operationId: `get_voice_settings_default`
- Auth (spec): — (tidak dideklarasikan)
- Respons: 200

### `DELETE /v1/voices/{voice_id}`
- Ringkasan: Delete Voice
- operationId: `delete_voice`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/voices/{voice_id}`
- Ringkasan: Get Voice
- operationId: `get_voice_by_id`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `with_settings` (query, opsional)
- Respons: 200, 422

### `POST /v1/voices/{voice_id}/edit`
- Ringkasan: Edit Voice
- operationId: `edit_voice`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/voices/{voice_id}/replicate-to-isolated-environment`
- Ringkasan: Replicate Voice To Isolated Environment
- operationId: `replicate_voice_to_isolated_environment`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/voices/{voice_id}/settings`
- Ringkasan: Get Voice Settings
- operationId: `get_voice_settings`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/voices/{voice_id}/settings/edit`
- Ringkasan: Edit Voice Settings
- operationId: `edit_voice_settings`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v2/voices`
- Ringkasan: Get Voices V2
- operationId: `get_user_voices_v2`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `next_page_token` (query, opsional), `page_size` (query, opsional), `search` (query, opsional), `sort` (query, opsional), `sort_direction` (query, opsional), `voice_type` (query, opsional), `category` (query, opsional), `fine_tuning_state` (query, opsional), `collection_id` (query, opsional), `gender` (query, opsional), `age` (query, opsional), `language` (query, opsional), `accent` (query, opsional), `use_cases` (query, opsional), `min_notice_period_days` (query, opsional), `include_custom_rates` (query, opsional), `include_live_moderated` (query, opsional), `high_quality` (query, opsional), `include_total_count` (query, opsional), `voice_ids` (query, opsional)
- Respons: 200, 422


## dubbing (20)

### `GET /v1/dubbing`
- Ringkasan: List Dubs
- operationId: `list_dubs`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `dubbing_status` (query, opsional), `dubbing_statuses` (query, opsional), `dubbing_models` (query, opsional), `target_language_codes` (query, opsional), `creation_sources` (query, opsional), `filter_by_creator` (query, opsional), `order_by` (query, opsional), `order_direction` (query, opsional)
- Respons: 200, 422

### `POST /v1/dubbing`
- Ringkasan: Dub A Video Or An Audio File
- operationId: `create_dubbing`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422

### `GET /v1/dubbing/resource/{dubbing_id}`
- Ringkasan: Get The Dubbing Resource For An Id.
- operationId: `get_dubbing_resource`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/dubbing/resource/{dubbing_id}/dub`
- Ringkasan: Dubs All Or Some Segments And Languages
- operationId: `dub`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/dubbing/resource/{dubbing_id}/language`
- Ringkasan: Add A Language To The Resource
- operationId: `add_language`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib)
- Request body: application/json
- Respons: 201, 422

### `POST /v1/dubbing/resource/{dubbing_id}/migrate-segments`
- Ringkasan: Move Segments Between Speakers
- operationId: `migrate_segments`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/dubbing/resource/{dubbing_id}/render/{language}`
- Ringkasan: Render Audio Or Video For The Given Language
- operationId: `render`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib), `language` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/dubbing/resource/{dubbing_id}/segment/{segment_id}`
- Ringkasan: Deletes A Single Segment
- operationId: `delete_segment`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib), `segment_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/dubbing/resource/{dubbing_id}/segment/{segment_id}/{language}`
- Ringkasan: Modify A Single Segment
- operationId: `update_segment_language`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib), `segment_id` (path, wajib), `language` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/dubbing/resource/{dubbing_id}/speaker`
- Ringkasan: Create A New Speaker
- operationId: `create_speaker`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `PATCH /v1/dubbing/resource/{dubbing_id}/speaker/{speaker_id}`
- Ringkasan: Update Metadata For A Speaker
- operationId: `update_speaker`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib), `speaker_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/dubbing/resource/{dubbing_id}/speaker/{speaker_id}/segment`
- Ringkasan: Create A Segment For The Speaker
- operationId: `create_clip`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib), `speaker_id` (path, wajib)
- Request body: application/json
- Respons: 201, 422

### `GET /v1/dubbing/resource/{dubbing_id}/speaker/{speaker_id}/similar-voices`
- Ringkasan: Search The Elevenlabs Library For Voices Similar To A Speaker.
- operationId: `get_similar_voices_for_speaker`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib), `speaker_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/dubbing/resource/{dubbing_id}/transcribe`
- Ringkasan: Transcribes Segments
- operationId: `transcribe`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/dubbing/resource/{dubbing_id}/translate`
- Ringkasan: Translates All Or Some Segments And Languages
- operationId: `translate`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/dubbing/{dubbing_id}`
- Ringkasan: Delete Dubbing
- operationId: `delete_dubbing`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/dubbing/{dubbing_id}`
- Ringkasan: Get Dubbing
- operationId: `get_dubbed_metadata`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/dubbing/{dubbing_id}/audio/{language_code}`
- Ringkasan: Get Dubbed File
- operationId: `get_dubbed_file`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib), `language_code` (path, wajib)
- Respons: 200, 403, 404, 425, 422

### `GET /v1/dubbing/{dubbing_id}/transcript/{language_code}`
- Ringkasan: Get Dubbed Transcript
- operationId: `get_dubbed_transcript_file`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib), `language_code` (path, wajib), `format_type` (query, opsional)
- Respons: 200, 403, 404, 425, 422

### `GET /v1/dubbing/{dubbing_id}/transcripts/{language_code}/format/{format_type}`
- Ringkasan: Retrieve A Transcript
- operationId: `get_dubbing_transcripts`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dubbing_id` (path, wajib), `language_code` (path, wajib), `format_type` (path, wajib)
- Respons: 200, 422


## Dubbing (17)

### `GET /v1/dubbing/project`
- Ringkasan: List Dubbing Projects
- operationId: `dubbing_project_list`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `status` (query, opsional), `sort_direction` (query, opsional)
- Respons: 200, 422

### `POST /v1/dubbing/project`
- Ringkasan: Create Dubbing Project
- operationId: `dubbing_project_create`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 201, 422

### `DELETE /v1/dubbing/project/{project_id}`
- Ringkasan: Delete Dubbing Project
- operationId: `dubbing_project_delete`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/dubbing/project/{project_id}`
- Ringkasan: Get Dubbing Project
- operationId: `dubbing_project_get`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/dubbing/project/{project_id}/language`
- Ringkasan: List Dubbing Language Targets
- operationId: `dubbing_language_list`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `cursor` (query, opsional), `page_size` (query, opsional), `status` (query, opsional)
- Respons: 200, 422

### `POST /v1/dubbing/project/{project_id}/language`
- Ringkasan: Create Dubbing Language Target
- operationId: `dubbing_language_create`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Request body: application/json
- Respons: 201, 422

### `DELETE /v1/dubbing/project/{project_id}/language/{language_id}`
- Ringkasan: Delete Dubbing Language Target
- operationId: `dubbing_language_delete`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `language_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/dubbing/project/{project_id}/language/{language_id}`
- Ringkasan: Get Dubbing Language Target
- operationId: `dubbing_language_get`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `language_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/dubbing/project/{project_id}/language/{language_id}/transcript`
- Ringkasan: Get Dubbing Target Transcript
- operationId: `dubbing_target_transcript_get`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `language_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/dubbing/project/{project_id}/language/{language_id}/transcript/regenerate`
- Ringkasan: Regenerate Dubbing Target
- operationId: `dubbing_target_transcript_regenerate`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `language_id` (path, wajib)
- Request body: application/json
- Respons: 202, 422

### `PATCH /v1/dubbing/project/{project_id}/language/{language_id}/transcript/segment/{segment_id}`
- Ringkasan: Update Dubbing Target Transcript Segment
- operationId: `dubbing_target_transcript_segment_update`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `language_id` (path, wajib), `segment_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `PATCH /v1/dubbing/project/{project_id}/language/{language_id}/transcript/segments`
- Ringkasan: Update Dubbing Target Transcript Segments
- operationId: `dubbing_target_transcript_segments_update`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `language_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/dubbing/project/{project_id}/transcript`
- Ringkasan: Get Dubbing Transcript
- operationId: `dubbing_transcript_get`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/dubbing/project/{project_id}/transcript/segment`
- Ringkasan: Add Dubbing Transcript Segment
- operationId: `dubbing_transcript_segment_add`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Request body: application/json
- Respons: 201, 422

### `DELETE /v1/dubbing/project/{project_id}/transcript/segment/{segment_id}`
- Ringkasan: Delete Dubbing Transcript Segment
- operationId: `dubbing_transcript_segment_delete`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `segment_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/dubbing/project/{project_id}/transcript/segment/{segment_id}`
- Ringkasan: Update Dubbing Transcript Segment
- operationId: `dubbing_transcript_segment_update`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib), `segment_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `PATCH /v1/dubbing/project/{project_id}/transcript/segments`
- Ringkasan: Update Dubbing Transcript Segments
- operationId: `dubbing_transcript_segments_update`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422


## Customer Support (15)

### `GET /v1/support/requesters`
- Ringkasan: List Support Requesters
- operationId: `list_requesters`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `ids` (query, opsional), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/support/requesters/sync/slack`
- Ringkasan: Sync Slack Requesters
- operationId: `sync_slack_requesters`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/support/sla-policies`
- Ringkasan: List Ticket Sla Policies
- operationId: `list_ticket_sla_policies`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `include_archived` (query, opsional), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/support/sla-policies`
- Ringkasan: Create Ticket Sla Policy
- operationId: `create_ticket_sla_policy`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/support/sla-policies/{policy_id}`
- Ringkasan: Get Ticket Sla Policy
- operationId: `get_ticket_sla_policy`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `policy_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/support/sla-policies/{policy_id}`
- Ringkasan: Update Ticket Sla Policy
- operationId: `update_ticket_sla_policy`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `policy_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/support/tags`
- Ringkasan: List Ticket Tags
- operationId: `list_ticket_tags`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `ids` (query, opsional), `include_archived` (query, opsional), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/support/tags`
- Ringkasan: Create Ticket Tag
- operationId: `create_ticket_tag`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 409, 422

### `PATCH /v1/support/tags/{tag_id}`
- Ringkasan: Update Ticket Tag
- operationId: `update_ticket_tag`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `tag_id` (path, wajib)
- Request body: application/json
- Respons: 200, 409, 422

### `GET /v1/support/tickets`
- Ringkasan: List Tickets
- operationId: `list_tickets`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `cursor` (query, opsional), `search` (query, opsional), `status` (query, opsional), `priority` (query, opsional), `sla_status` (query, opsional), `deadline_status` (query, opsional), `requester_user_id` (query, opsional), `assignee_id` (query, opsional), `tag_ids` (query, opsional), `unassigned` (query, opsional), `sort_by` (query, opsional), `sort_direction` (query, opsional)
- Respons: 200, 422

### `POST /v1/support/tickets`
- Ringkasan: Create Ticket
- operationId: `create_ticket`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 201, 422

### `DELETE /v1/support/tickets/{ticket_id}`
- Ringkasan: Delete Ticket
- operationId: `delete_ticket`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `ticket_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/support/tickets/{ticket_id}`
- Ringkasan: Get Ticket
- operationId: `get_ticket`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `ticket_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/support/tickets/{ticket_id}`
- Ringkasan: Update Ticket
- operationId: `update_ticket`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `ticket_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/support/tickets/{ticket_id}/messages`
- Ringkasan: Create Ticket Message
- operationId: `create_ticket_message`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `ticket_id` (path, wajib)
- Request body: application/json
- Respons: 201, 422


## Flows (14)

### `GET /v1/flows/image`
- Ringkasan: List Image Generations
- operationId: `list_image_generations`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `status` (query, opsional), `model_id` (query, opsional)
- Respons: 200, 422

### `POST /v1/flows/image`
- Ringkasan: Create Image Generation
- operationId: `create_image_generation`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/flows/image/{generation_id}`
- Ringkasan: Get Image Generation
- operationId: `get_image_generation`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `generation_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/flows/templates`
- Ringkasan: List Templates
- operationId: `list_public_templates`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `versions_per_template` (query, opsional), `search` (query, opsional)
- Respons: 200, 422

### `GET /v1/flows/templates/{template_id}`
- Ringkasan: Get Template
- operationId: `get_public_template`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `template_id` (path, wajib), `versions_per_template` (query, opsional)
- Respons: 200, 422

### `GET /v1/flows/templates/{template_id}/runs`
- Ringkasan: List Template Runs
- operationId: `list_public_template_runs`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `template_id` (path, wajib), `cursor` (query, opsional), `page_size` (query, opsional), `version_id` (query, opsional)
- Respons: 200, 422

### `POST /v1/flows/templates/{template_id}/runs`
- Ringkasan: Create Template Run
- operationId: `create_public_template_run`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `template_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/flows/templates/{template_id}/runs/{run_id}`
- Ringkasan: Get Template Run
- operationId: `get_public_template_run`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `template_id` (path, wajib), `run_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/flows/text-to-speech`
- Ringkasan: List Speech Generations
- operationId: `list_text_to_speech_generations`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `status` (query, opsional), `model_id` (query, opsional)
- Respons: 200, 422

### `POST /v1/flows/text-to-speech`
- Ringkasan: Create Speech Generation
- operationId: `create_text_to_speech_generation`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/flows/text-to-speech/{generation_id}`
- Ringkasan: Get Speech Generation
- operationId: `get_text_to_speech_generation`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `generation_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/flows/video`
- Ringkasan: List Video Generations
- operationId: `list_video_generations`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `status` (query, opsional), `model_id` (query, opsional)
- Respons: 200, 422

### `POST /v1/flows/video`
- Ringkasan: Create Video Generation
- operationId: `create_video_generation`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/flows/video/{generation_id}`
- Ringkasan: Get Video Generation
- operationId: `get_video_generation`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `generation_id` (path, wajib)
- Respons: 200, 422


## pvc-voices (14)

### `POST /v1/voices/pvc`
- Ringkasan: Create Pvc Voice
- operationId: `create_pvc_voice`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/voices/pvc/{voice_id}`
- Ringkasan: Edit Pvc Voice
- operationId: `edit_pvc_voice`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/voices/pvc/{voice_id}/captcha`
- Ringkasan: Get Pvc Voice Captcha
- operationId: `get_pvc_voice_captcha`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/voices/pvc/{voice_id}/captcha`
- Ringkasan: Verify Pvc Voice Captcha
- operationId: `verify_pvc_voice_captcha`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/voices/pvc/{voice_id}/samples`
- Ringkasan: Add Samples To Pvc Voice
- operationId: `add_pvc_voice_samples`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `DELETE /v1/voices/pvc/{voice_id}/samples/{sample_id}`
- Ringkasan: Delete Pvc Voice Sample
- operationId: `delete_pvc_voice_sample`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `sample_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/voices/pvc/{voice_id}/samples/{sample_id}`
- Ringkasan: Update Pvc Voice Sample
- operationId: `edit_pvc_voice_sample`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `sample_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/voices/pvc/{voice_id}/samples/{sample_id}/audio`
- Ringkasan: Retrieve Voice Sample Audio
- operationId: `get_pvc_sample_audio`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `sample_id` (path, wajib), `remove_background_noise` (query, opsional)
- Respons: 200, 422

### `POST /v1/voices/pvc/{voice_id}/samples/{sample_id}/separate-speakers`
- Ringkasan: Start Speaker Separation
- operationId: `start_speaker_separation`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `sample_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/voices/pvc/{voice_id}/samples/{sample_id}/speakers`
- Ringkasan: Retrieve Speaker Separation Status
- operationId: `get_pvc_sample_speakers`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `sample_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/voices/pvc/{voice_id}/samples/{sample_id}/speakers/{speaker_id}/audio`
- Ringkasan: Retrieve Separated Speaker Audio
- operationId: `get_speaker_audio`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `sample_id` (path, wajib), `speaker_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/voices/pvc/{voice_id}/samples/{sample_id}/waveform`
- Ringkasan: Retrieve Voice Sample Visual Waveform
- operationId: `get_pvc_sample_visual_waveform`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `sample_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/voices/pvc/{voice_id}/train`
- Ringkasan: Run Pvc Training
- operationId: `run_pvc_voice_training`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/voices/pvc/{voice_id}/verification`
- Ringkasan: Request Manual Verification
- operationId: `request_pvc_manual_verification`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422


## productions (11)

### `GET /v1/productions/orders`
- Ringkasan: List Orders
- operationId: `public_list_orders`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `offset` (query, opsional), `status` (query, opsional), `start_date` (query, opsional), `end_date` (query, opsional)
- Respons: 200, 422

### `POST /v1/productions/orders`
- Ringkasan: Create Order
- operationId: `public_create_order`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/productions/orders/languages/{order_item_kind}`
- Ringkasan: Get Available Languages
- operationId: `public_get_available_languages`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `order_item_kind` (path, wajib)
- Respons: 200, 422

### `GET /v1/productions/orders/{order_id}`
- Ringkasan: Get Order
- operationId: `public_get_order`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `order_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/productions/orders/{order_id}`
- Ringkasan: Update Order
- operationId: `public_update_order`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `order_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `GET /v1/productions/orders/{order_id}/deliverables`
- Ringkasan: Get Order Deliverables
- operationId: `public_get_order_deliverables`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `order_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/productions/orders/{order_id}/items`
- Ringkasan: Upsert Order Item
- operationId: `public_upsert_order_item`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `order_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/productions/orders/{order_id}/items/{item_id}`
- Ringkasan: Remove Order Item
- operationId: `public_remove_order_item`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `order_id` (path, wajib), `item_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/productions/orders/{order_id}/media`
- Ringkasan: Register Media
- operationId: `public_register_media`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `order_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `GET /v1/productions/orders/{order_id}/media/{media_id}`
- Ringkasan: Get Media Info
- operationId: `public_get_media_info`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `order_id` (path, wajib), `media_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/productions/orders/{order_id}/submit`
- Ringkasan: Submit Order
- operationId: `public_submit_order`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `order_id` (path, wajib)
- Respons: 200, 422


## Pronunciation Dictionary (9)

### `GET /v1/pronunciation-dictionaries`
- Ringkasan: Get Pronunciation Dictionaries
- operationId: `get_pronunciation_dictionaries_metadata`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `sort` (query, opsional), `sort_direction` (query, opsional), `include_archived` (query, opsional)
- Respons: 200, 422

### `POST /v1/pronunciation-dictionaries/add-from-file`
- Ringkasan: Add A Pronunciation Dictionary
- operationId: `add_from_file`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/pronunciation-dictionaries/add-from-rules`
- Ringkasan: Add A Pronunciation Dictionary
- operationId: `add_from_rules`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/pronunciation-dictionaries/{dictionary_id}/{version_id}/download`
- Ringkasan: Get A Pls File With A Pronunciation Dictionary Version Rules
- operationId: `get_pronunciation_dictionary_version_pls`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `dictionary_id` (path, wajib), `version_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/pronunciation-dictionaries/{pronunciation_dictionary_id}`
- Ringkasan: Get Metadata For A Pronunciation Dictionary
- operationId: `get_pronunciation_dictionary_metadata`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `pronunciation_dictionary_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/pronunciation-dictionaries/{pronunciation_dictionary_id}`
- Ringkasan: Update Pronunciation Dictionary
- operationId: `patch_pronunciation_dictionary`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `pronunciation_dictionary_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/pronunciation-dictionaries/{pronunciation_dictionary_id}/add-rules`
- Ringkasan: Add Rules To The Pronunciation Dictionary
- operationId: `add_rules`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `pronunciation_dictionary_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/pronunciation-dictionaries/{pronunciation_dictionary_id}/remove-rules`
- Ringkasan: Remove Rules From The Pronunciation Dictionary
- operationId: `remove_rules`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `pronunciation_dictionary_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/pronunciation-dictionaries/{pronunciation_dictionary_id}/set-rules`
- Ringkasan: Set Rules On The Pronunciation Dictionary
- operationId: `set_rules`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `pronunciation_dictionary_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422


## Realtime (8)

### `POST /v1/convai/realtime/client_secrets`
- Ringkasan: Create Realtime Client Secret
- operationId: `create_realtime_session`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/realtime/conversation-groups`
- Ringkasan: List Realtime Conversation Groups
- operationId: `list_conversation_groups_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `search` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/realtime/conversation-groups`
- Ringkasan: Create Realtime Conversation Group
- operationId: `create_conversation_group_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/realtime/conversation-groups/{conversation_group_id}`
- Ringkasan: Delete Realtime Conversation Group
- operationId: `delete_conversation_group_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_group_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/convai/realtime/conversation-groups/{conversation_group_id}`
- Ringkasan: Get Realtime Conversation Group
- operationId: `get_conversation_group_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_group_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/convai/realtime/conversation-groups/{conversation_group_id}`
- Ringkasan: Update Realtime Conversation Group
- operationId: `update_conversation_group_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_group_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `DELETE /v1/convai/realtime/conversations/{conversation_id}/conversation-group`
- Ringkasan: Clear Realtime Conversation Group
- operationId: `clear_conversation_group_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Respons: 200, 422

### `PUT /v1/convai/realtime/conversations/{conversation_id}/conversation-group`
- Ringkasan: Set Realtime Conversation Group
- operationId: `set_conversation_group_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422


## Conversational AI (7)

### `POST /v1/convai/knowledge-base/bulk-move`
- Ringkasan: Bulk Move Entities To Folder
- operationId: `post_knowledge_base_bulk_move_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/crawl`
- Ringkasan: List Ongoing And Recent Crawl Jobs Created By A User
- operationId: `list_crawl_jobs_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `include_job_ids` (query, opsional), `page_size` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/crawl`
- Ringkasan: Create Crawl Job
- operationId: `create_crawl_job_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `GET /v1/convai/knowledge-base/crawl/{crawl_job_id}`
- Ringkasan: Get Crawl Job Details
- operationId: `get_crawl_job_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `crawl_job_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/crawl/{crawl_job_id}/cancel`
- Ringkasan: Cancel Crawl Job
- operationId: `cancel_crawl_job_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `crawl_job_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/folder`
- Ringkasan: Create Folder
- operationId: `create_folder_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/knowledge-base/{document_id}/move`
- Ringkasan: Move Entity To Folder
- operationId: `post_knowledge_base_move_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `document_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422


## music-generation (7)

### `POST /v1/music`
- Ringkasan: Compose Music
- operationId: `generate`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/music/detailed`
- Ringkasan: Compose Music With A Detailed Response
- operationId: `compose_detailed`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/music/detailed/stream`
- Ringkasan: Stream Composed Music With A Detailed Response
- operationId: `compose_detailed_stream`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/music/plan`
- Ringkasan: Generate Composition Plan
- operationId: `compose_plan`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/music/stem-separation`
- Ringkasan: Stem Separation
- operationId: `separate_song_stems`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/music/stream`
- Ringkasan: Stream Composed Music
- operationId: `stream_compose`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/music/upload`
- Ringkasan: Upload Music
- operationId: `upload_song`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422


## Speech Engine (6)

### `GET /v1/speech-engine`
- Ringkasan: List Speech Engines
- operationId: `list_speech_engines`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `search` (query, opsional), `sort_direction` (query, opsional), `sort_by` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422

### `POST /v1/speech-engine`
- Ringkasan: Create Speech Engine
- operationId: `create_speech_engine`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 201, 422

### `DELETE /v1/speech-engine/{speech_engine_id}`
- Ringkasan: Delete Speech Engine
- operationId: `delete_speech_engine`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `speech_engine_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/speech-engine/{speech_engine_id}`
- Ringkasan: Get Speech Engine
- operationId: `get_speech_engine`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `speech_engine_id` (path, wajib)
- Respons: 200, 422

### `PATCH /v1/speech-engine/{speech_engine_id}`
- Ringkasan: Update Speech Engine
- operationId: `update_speech_engine`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `speech_engine_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/speech-engine/{speech_engine_id}/duplicate`
- Ringkasan: Duplicate Speech Engine
- operationId: `duplicate_speech_engine`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `speech_engine_id` (path, wajib)
- Request body: application/json
- Respons: 201, 422


## music-finetunes (5)

### `GET /v1/music/finetunes`
- Ringkasan: Get Music Finetunes
- operationId: `get_finetunes`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `cursor` (query, opsional), `page_size` (query, opsional), `visibility` (query, opsional), `created_by` (query, opsional), `sort` (query, opsional), `sort_direction` (query, opsional)
- Respons: 200, 422

### `POST /v1/music/finetunes`
- Ringkasan: Create Music Finetune
- operationId: `create_finetune`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 201, 403, 404, 422

### `DELETE /v1/music/finetunes/{finetune_id}`
- Ringkasan: Delete Music Finetune
- operationId: `delete_finetune`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `finetune_id` (path, wajib)
- Respons: 200, 403, 404, 422

### `GET /v1/music/finetunes/{finetune_id}`
- Ringkasan: Get Music Finetune
- operationId: `get_finetune`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `finetune_id` (path, wajib)
- Respons: 200, 403, 404, 422

### `PATCH /v1/music/finetunes/{finetune_id}`
- Ringkasan: Update Music Finetune
- operationId: `update_finetune`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `finetune_id` (path, wajib)
- Request body: application/json
- Respons: 200, 403, 404, 422


## speech-history (5)

### `GET /v1/history`
- Ringkasan: List Generated Items
- operationId: `get_speech_history`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `start_after_history_item_id` (query, opsional), `voice_id` (query, opsional), `model_id` (query, opsional), `date_before_unix` (query, opsional), `date_after_unix` (query, opsional), `sort_direction` (query, opsional), `search` (query, opsional), `source` (query, opsional), `sources` (query, opsional)
- Respons: 200, 422

### `POST /v1/history/download`
- Ringkasan: Download History Items
- operationId: `download_speech_history_items`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 400, 422

### `DELETE /v1/history/{history_item_id}`
- Ringkasan: Delete History Item
- operationId: `delete_speech_history_item`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `history_item_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/history/{history_item_id}`
- Ringkasan: Get History Item
- operationId: `get_speech_history_item_by_id`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `history_item_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/history/{history_item_id}/audio`
- Ringkasan: Get Audio From History Item
- operationId: `get_audio_full_from_speech_history_item`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `history_item_id` (path, wajib)
- Respons: 200, 422


## text-to-voice (5)

### `POST /v1/text-to-voice`
- Ringkasan: Create A New Voice From Voice Preview
- operationId: `create_voice`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 409, 422

### `POST /v1/text-to-voice/create-previews`
- Ringkasan: [Deprecated] Generate A Voice Preview From Description
- operationId: `text_to_voice`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional)
- Request body: application/json
- Respons: 200, 409, 422

### `POST /v1/text-to-voice/design`
- Ringkasan: Design A Voice.
- operationId: `text_to_voice_design`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional)
- Request body: application/json
- Respons: 200, 409, 422

### `GET /v1/text-to-voice/{generated_voice_id}/stream`
- Ringkasan: Text To Voice Preview Streaming
- operationId: `text_to_voice_preview_stream`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `generated_voice_id` (path, wajib)
- Respons: 200, 422

### `POST /v1/text-to-voice/{voice_id}/remix`
- Ringkasan: Remix A Voice.
- operationId: `text_to_voice_remix`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `output_format` (query, opsional)
- Request body: application/json
- Respons: 200, 409, 422


## Assets (4)

### `GET /v1/assets`
- Ringkasan: List Assets
- operationId: `list_assets`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `cursor` (query, opsional), `search` (query, opsional)
- Respons: 200, 422

### `POST /v1/assets`
- Ringkasan: Upload Asset
- operationId: `upload_asset`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422

### `DELETE /v1/assets/{asset_id}`
- Ringkasan: Delete Asset
- operationId: `delete_asset_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `asset_id` (path, wajib)
- Respons: 204, 422

### `GET /v1/assets/{asset_id}`
- Ringkasan: Get Asset
- operationId: `get_asset`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `asset_id` (path, wajib)
- Respons: 200, 422


## audio-isolation (4)

### `POST /v1/audio-isolation`
- Ringkasan: Audio Isolation
- operationId: `audio_isolation`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422

### `GET /v1/audio-isolation/history`
- Ringkasan: Get Audio Isolation History
- operationId: `get_audio_isolation_history`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `page_size` (query, opsional), `page` (query, opsional), `search` (query, opsional)
- Respons: 200, 422

### `DELETE /v1/audio-isolation/history/{history_item_id}`
- Ringkasan: Delete Audio Isolation History Item
- operationId: `delete_audio_isolation_history_item`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `history_item_id` (path, wajib)
- Respons: 204, 422

### `POST /v1/audio-isolation/stream`
- Ringkasan: Audio Isolation Stream
- operationId: `audio_isolation_stream`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422


## audio-native (4)

### `POST /v1/audio-native`
- Ringkasan: Creates Audio Native Enabled Project.
- operationId: `create_audio_native_project`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/audio-native/content`
- Ringkasan: Update Audio-Native Content From Url
- operationId: `audio_native_update_content_from_url`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/audio-native/{project_id}/content`
- Ringkasan: Update Audio-Native Project Content
- operationId: `audio_native_project_update_content_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Request body: multipart/form-data
- Respons: 200, 422

### `GET /v1/audio-native/{project_id}/settings`
- Ringkasan: Get Audio Native Project Settings
- operationId: `get_audio_native_project_settings_endpoint`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `project_id` (path, wajib)
- Respons: 200, 422


## text-to-dialogue (4)

### `POST /v1/text-to-dialogue`
- Ringkasan: Text To Dialogue (Multi-Voice)
- operationId: `text_to_dialogue`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/text-to-dialogue/stream`
- Ringkasan: Text To Dialogue (Multi-Voice) Streaming
- operationId: `text_to_dialogue_stream`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/text-to-dialogue/stream/with-timestamps`
- Ringkasan: Text To Dialogue Streaming With Timestamps
- operationId: `text_to_dialogue_stream_with_timestamps`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/text-to-dialogue/with-timestamps`
- Ringkasan: Text To Dialogue With Timestamps
- operationId: `text_to_dialogue_full_with_timestamps`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422


## text-to-speech (4)

### `POST /v1/text-to-speech/{voice_id}`
- Ringkasan: Text To Speech
- operationId: `text_to_speech_full`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `enable_logging` (query, opsional), `optimize_streaming_latency` (query, opsional), `output_format` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/text-to-speech/{voice_id}/stream`
- Ringkasan: Text To Speech Streaming
- operationId: `text_to_speech_stream`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `enable_logging` (query, opsional), `optimize_streaming_latency` (query, opsional), `output_format` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/text-to-speech/{voice_id}/stream/with-timestamps`
- Ringkasan: Text To Speech Streaming With Timestamps
- operationId: `text_to_speech_stream_with_timestamps`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `enable_logging` (query, opsional), `optimize_streaming_latency` (query, opsional), `output_format` (query, opsional)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/text-to-speech/{voice_id}/with-timestamps`
- Ringkasan: Text To Speech With Timestamps
- operationId: `text_to_speech_full_with_timestamps`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `enable_logging` (query, opsional), `optimize_streaming_latency` (query, opsional), `output_format` (query, opsional)
- Request body: application/json
- Respons: 200, 422


## access:all (3)

### `POST /v1/workspace/analytics/query/usage-by-product-over-time`
- Ringkasan: Get Workspace Usage
- operationId: `usage_by_product_over_time`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/workspace/analytics/requests`
- Ringkasan: List Api Requests
- operationId: `requests_list`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422

### `POST /v1/workspace/analytics/usage`
- Ringkasan: Get Workspace Cost Usage
- operationId: `workspace_usage`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: application/json
- Respons: 200, 422


## speech-to-text (3)

### `POST /v1/speech-to-text`
- Ringkasan: Speech To Text
- operationId: `speech_to_text`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `token` (query, opsional), `enable_logging` (query, opsional)
- Request body: multipart/form-data
- Respons: 200, 202, 422

### `DELETE /v1/speech-to-text/transcripts/{transcription_id}`
- Ringkasan: Delete Transcript By Id
- operationId: `delete_transcript_by_id`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `transcription_id` (path, wajib)
- Respons: 200, 401, 422

### `GET /v1/speech-to-text/transcripts/{transcription_id}`
- Ringkasan: Get Transcript By Id
- operationId: `get_transcript_by_id`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `transcription_id` (path, wajib)
- Respons: 200, 401, 404, 422


## Agents Workspace Analytics (2)

### `POST /v1/convai/conversations/{conversation_id}/analysis/evaluations/run`
- Ringkasan: Run Conversation Evaluation
- operationId: `run_conversation_evaluations`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Request body: application/json
- Respons: 200, 422

### `POST /v1/convai/conversations/{conversation_id}/analysis/run`
- Ringkasan: Run Conversation Analysis
- operationId: `run_conversation_analysis`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `conversation_id` (path, wajib)
- Respons: 200, 422


## samples (2)

### `DELETE /v1/voices/{voice_id}/samples/{sample_id}`
- Ringkasan: Delete Sample
- operationId: `delete_sample`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `sample_id` (path, wajib)
- Respons: 200, 422

### `GET /v1/voices/{voice_id}/samples/{sample_id}/audio`
- Ringkasan: Get Audio From Sample
- operationId: `get_audio_from_sample`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `sample_id` (path, wajib)
- Respons: 200, 422


## voice-changer (2)

### `POST /v1/voice-changer/{voice_id}`
- Ringkasan: Voice Changer
- operationId: `speech_to_speech_full`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `enable_logging` (query, opsional), `optimize_streaming_latency` (query, opsional), `output_format` (query, opsional)
- Request body: multipart/form-data
- Respons: 200, 422

### `POST /v1/voice-changer/{voice_id}/stream`
- Ringkasan: Voice Changer Streaming
- operationId: `speech_to_speech_stream`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `voice_id` (path, wajib), `enable_logging` (query, opsional), `optimize_streaming_latency` (query, opsional), `output_format` (query, opsional)
- Request body: multipart/form-data
- Respons: 200, 422


## Agents Insights (1)

### `GET /v1/convai/agents/{agent_id}/topics`
- Ringkasan: Get Agent Conversation Topics
- operationId: `get_agent_topics_route`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `agent_id` (path, wajib), `page_size` (query, opsional), `sort_by` (query, opsional), `sort_direction` (query, opsional), `from_unix_secs` (query, opsional), `to_unix_secs` (query, opsional), `include_evaluation_criteria` (query, opsional), `cursor` (query, opsional)
- Respons: 200, 422


## Single Use Token (1)

### `POST /v1/single-use-token/{token_type}`
- Ringkasan: Create Single Use Token
- operationId: `get_single_use_token`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `token_type` (path, wajib), `max_session_duration_seconds` (query, opsional)
- Respons: 200, 422


## audio-effects (1)

### `GET /v1/audio-effects/catalog`
- Ringkasan: Get Audio Effects Catalog
- operationId: `get_audio_effects_catalog`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422


## content-provenance (1)

### `POST /v1/content-provenance/watermark`
- Ringkasan: Check Watermark
- operationId: `check_content_provenance_watermark`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422


## forced-alignment (1)

### `POST /v1/forced-alignment`
- Ringkasan: Create Forced Alignment
- operationId: `forced_alignment`
- Auth (spec): `xi-api-key` dideklarasikan
- Request body: multipart/form-data
- Respons: 200, 422


## models (1)

### `GET /v1/models`
- Ringkasan: Get Models
- operationId: `get_models`
- Auth (spec): `xi-api-key` dideklarasikan
- Respons: 200, 422


## sound-generation (1)

### `POST /v1/sound-generation`
- Ringkasan: Sound Generation
- operationId: `sound_generation`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: application/json
- Respons: 200, 422


## video-to-music (1)

### `POST /v1/music/video-to-music`
- Ringkasan: Video To Music
- operationId: `video_to_music`
- Auth (spec): `xi-api-key` dideklarasikan
- Parameter: `output_format` (query, opsional), `enable_logging` (query, opsional)
- Request body: multipart/form-data
- Respons: 200, 403, 422

