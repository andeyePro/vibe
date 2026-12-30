from smoke._core import *
from smoke.checks_01_launcher_basics_and_codecheck import *
from smoke.checks_02_image_drift_and_learning import *
from smoke.checks_03_vibecopy_and_watcher import *
from smoke.checks_04_hooks_guards import *
from smoke.checks_05_numbering_hook import *
from smoke.checks_06_autoresume_and_sharedrepos import *
from smoke.checks_07_sharedrepos_cycles import *
from smoke.checks_08_credential_and_contentscan import *
from smoke.checks_09_openproject_and_scanner import *
from smoke.checks_10_pathwarn_and_hunkdiff import *
from smoke.checks_11_patrotation_and_firewall import *
from smoke.checks_12_harness_lints import *
from smoke.checks_13_spec_first import *
from smoke.checks_14_profiles import *
from smoke.checks_15_extra_domains import *
from smoke.checks_16_domain_refresh import *
from smoke.checks_17_delegation import *
from smoke.checks_18_codex_runtime import *
from smoke.checks_19_codex_supervisor import *
from smoke.checks_20_linux_host import *
from smoke.checks_21_codex_supervisor_c2 import *
from smoke.checks_22_codex_agent import *
from smoke.checks_23_codex_panel import *
from smoke.checks_24_codex_context import *
from smoke.checks_25_codex_supervised_launch import *
from smoke.checks_27_supervisor_control import *
from smoke.checks_28_taskandi_client import (
    test_taskandi_fixture_contract, test_cost_estimate_validation,
    test_usage_help_names_usage_subcommand,
)
from smoke.checks_29_taskandi_binding_usage import (
    test_launcher_parser_and_task_binding, test_client_binding_and_usage,
    test_installed_taskandi_symlink_executes_commands,
    test_wave0_no_bare_assert_in_hardened_smoke_files,
    test_wave0_checks27_communicate_calls_guarded,
    test_wave0_item28_absent_probe_survives_ambient_task_ref,
    test_wave0_supervisor_state_reads_no_bare_double_subscript,
)

from smoke.checks_26_mac_build import *
from smoke.checks_31_mac_build_recovery import *
from smoke.checks_30_supervisor_reconciliation import *
from smoke.checks_32_managed_vendor_trust import *
from smoke.checks_33_host_onboarding import *
from smoke.checks_34_docker_hygiene import *
from smoke.checks_35_vsss_stop_guard import *
from smoke.checks_36_native_usage_wait import *
from smoke.checks_37_capabilities import *
from smoke.checks_38_vibe_shot import *
from smoke.checks_39_auto_update import *
from smoke.checks_40_delegate_connection import *
from smoke.checks_41_codex_continuation import *
from smoke.checks_42_session_safety import *
from smoke.checks_43_op_diagnostics import *
from smoke.checks_44_codex_remote import *
from smoke.checks_45_model_policy import *
from smoke.checks_46_link_opener import *
from smoke.checks_47_taskandi_contract_v2 import *
from smoke.checks_48_vibe_link import *
from smoke.checks_49_vibe_link_hardening import *
from smoke.checks_50_taskandi_http import *
from smoke.checks_52_taskandi_http_more import *
from smoke.checks_55_taskandi_http_review import *
from smoke.checks_56_vibe_link_install import *
from smoke.checks_53_taskandi_decide import *
from smoke.checks_54_harness_prose import *
from smoke.checks_57_taskandi_decide_review import *
from smoke.checks_58_taskandi_v23 import *
from smoke.checks_59_taskandi_v23_more import *
from smoke.checks_60_taskandi_v23_review import *
from smoke.checks_61_taskandi_propose import *
from smoke.checks_62_taskandi_propose_more import *
from smoke.checks_63_taskandi_propose_cycle2 import *
from smoke.checks_64_readme_taskandi import *
from smoke.checks_65_codex_allow_hardening import *
from smoke.checks_66_guard_model import *

def main() -> int:
    test_docker_preflight_is_shared_and_mac_start_preserves_target()
    test_missing_host_cli_installs_only_after_consent_and_reuses_login()
    test_concurrent_setup_retains_both_project_grants()
    test_host_cli_refuses_explicit_container_marker_portably()
    test_memory_binding_spaces_private_and_unsafe_file_refusals()
    test_setup_preserves_domains_creates_consent_and_is_idempotent()
    test_read_only_overlap_and_unsafe_setup_controls_refuse_before_writes()
    test_initial_git_add_after_setup_stages_only_user_files()
    test_container_request_is_private_local_exact_and_has_no_host_authority()
    test_take_agent_host_only_consumes_and_persists_canonical_memory()
    test_fresh_folder_no_request_needs_no_git_and_autonomy_refuses()
    test_tracked_linked_and_malformed_requests_refuse()
    test_wrapper_targets_launched_workspace_from_nested_cwd()
    test_plain_launcher_consent_and_remembered_precedence()
    test_switch_after_exit_clean_unsupervised_cleanup_then_plain_reexec()
    test_source_check_rejects_unsafe_auth_metadata()
    test_docker_install_hardens_vendor_and_shared_tree_before_final_user()
    test_liveness_managed_prefix_protected_fixture_and_mutability_refusals()
    test_entry_clears_caller_node_environment_before_cli()
    run_supervisor_tests([
        test_codex_supervisor_c30_lost_start_never_dispatches_again_before_reconciliation,
        test_codex_supervisor_c30_reconciliation_rejects_stale_or_invalid_evidence,
        test_codex_supervisor_c30_final_marker_is_final_unindented_plain_text_only,
        test_codex_supervisor_c30_existing_mode0644_log_is_repaired_before_first_dispatch,
        test_codex_supervisor_c30_subreaper_reaps_detached_descendants,
        test_codex_supervisor_c30_unconfirmed_cleanup_retains_ownership_lock,
        test_codex_supervisor_c30_task_ref_is_forwarded_and_bound_on_resume,
        test_codex_supervisor_c30_hostile_workspace_python_modules_never_run,
        test_codex_supervisor_c30_hardlinked_and_foreign_logs_refuse_before_server,
        test_codex_supervisor_c30_fsync_failure_prevents_dispatch,
        test_codex_supervisor_c30_default_mapping_and_endpoint_changes_refuse_resume,
        test_codex_supervisor_c30_pinned_client_rejects_changed_config,
    ])
    test_client_retains_snapshot_and_private_evidence_across_disconnect_and_replay()
    test_host_receipt_identity_unknown_recovery_and_config_rejection()
    test_symlink_descriptors_and_detached_child_cleanup()
    test_cleanup_failure_retains_unknown_receipt_and_cancellation_is_bounded()
    test_ssh_config_parser_preserves_spaced_and_quoted_known_host_path()
    test_mac_build_client_snapshot_and_config_boundary()
    test_mac_build_client_git_and_symlink_ancestor_boundaries()
    test_mac_build_protocol_rejects_malformed_snapshot_before_stage()
    test_mac_build_transport_fixed_argv_and_no_shell_injection()
    test_mac_build_transport_lifecycle_and_response_binding()
    test_mac_build_host_atomic_execution_replay_and_evidence()
    test_mac_build_host_failure_artifact_and_doctor_fixtures()
    test_taskandi_fixture_contract()
    test_launcher_parser_and_task_binding()
    test_client_binding_and_usage()
    test_installed_taskandi_symlink_executes_commands()
    run_supervisor_tests([
        test_codex_supervisor_c27_live_lock_rejects_duplicate_and_new_run,
        test_codex_supervisor_c27_stale_lock_needs_explicit_reconciliation,
        test_codex_supervisor_c27_stop_is_token_scoped_and_cancellable,
        test_codex_supervisor_c27_final_marker_and_matching_identity_only,
        test_codex_supervisor_c27_stop_during_active_turn_is_bounded,
        test_codex_supervisor_c27_status_and_unsafe_persistence_fail_closed,
        test_codex_supervisor_c27_killed_active_turn_requires_reconciliation_not_replay,
        test_codex_supervisor_c27_unconfirmed_turn_start_is_not_automatically_retried,
    ])
    test_codex_supervised_parser()
    test_codex_supervised_entry_requires_gate()
    test_codex_context_discovery_defaults_and_git_root()
    test_codex_context_config_constraints()
    test_codex_context_missing_helpers_are_false()
    test_codex_context_prompt_prefix_routes_session_and_fm2c()
    test_codex_context_docker_installs_delegate()
    test_codex_context_openai_roles_route_usage_and_policy()
    test_help()
    test_help_is_header_only()
    test_version()
    test_private_files_stay_untracked()
    test_install_path_help()
    test_repo_owner_selection()
    test_install_preflight()
    test_licence_state()
    test_env_hint_fresh()
    test_env_hint_idempotent()
    test_env_hint_preserves_user_content()
    test_docker_hints_fresh()
    test_docker_hints_heals_bool()
    test_docker_hints_respects_user_string()
    test_docker_hints_malformed_json()
    test_docker_hints_non_dict_features()
    test_install_detects_local_clone()
    test_install_falls_back_to_vibe_src()
    test_token_helpers()
    test_op_mcp_creds_lookup()
    test_code_check_json_clean_exit_and_valid_json()
    test_code_check_json_top_level_keys()
    test_code_check_json_finding_schema()
    test_code_check_json_findings_exit1_and_count()
    test_code_check_json_stdout_only_json()
    test_code_check_json_human_mode_unchanged()
    test_code_check_json_missing_shellcheck()
    test_code_check_json_help_mentions_flag()
    test_code_check_json_summary_counts()
    test_code_check_json_same_target_list()
    test_task025_ac1_git_hooks_in_default_set()
    test_task025_ac2_is_shell_script_predicate()
    test_task025_ac3_env_seam_exact_list()
    test_task025_ac4_unset_and_empty_env_falls_through_to_default()
    test_task025_ac5_real_run_green_and_larger_set()
    test_task025_ac7_no_scripts_source_text_replace()
    test_task025_ac8_code_check_py_compile()
    test_vibe_resume_args_fresh()
    test_vibe_resume_args_continue()
    test_vibe_resume_args_resume_picker()
    test_vibe_resume_args_resume_uid()
    test_vibe_is_uuid()
    test_vibe_help_mentions_continue_and_resume()
    test_parse_args_no_args()
    test_parse_args_leading_continue()
    test_parse_args_project_only()
    test_parse_args_project_then_continue()
    test_parse_args_continue_then_project()
    test_parse_args_project_then_resume_uid()
    test_parse_args_project_then_resume_picker()
    test_parse_args_project_then_rebuild()
    test_parse_args_two_positionals_rejected()
    test_parse_args_unknown_flag_rejected()
    test_parse_args_fable()
    test_parse_args_model_explicit()
    test_parse_args_model_missing_value_rejected()
    test_parse_args_model_injection_rejected()
    test_vibe_is_model_id()
    test_vibe_model_args_fresh()
    test_vibe_model_args_set()
    test_vibe_fable_billing_phase()
    test_vibe_auto_resume_helpers()
    test_vibe_auto_resume_deactivate()
    test_vibe_auto_resume_heartbeat_write()
    test_vibe_auto_resume_stalled()
    test_vibe_settings_heartbeat_hooks()
    test_vibe_supervised_launch_text()
    test_vibe_stall_watchdog_functional()
    test_vibe_awaiting_human_hooks_in_settings()
    test_vibe_gitignore_heartbeat_pattern()
    test_vibe_task016_docs()
    test_vibe_statusline()
    test_vibe_statusline_rate_limit_side_effect()
    test_vibe_auto_resume_effective_wait()
    test_vibe_help_mentions_fable_and_model()
    test_ac1_no_container()
    test_ac2_matching_image()
    test_ac3_drifted_image()
    test_ac4_remove_existing_flag_rebuild_true_drift_marker()
    test_ac4_remove_existing_flag_rebuild_true_no_drift()
    test_ac4_remove_existing_flag_no_rebuild_drift_marker()
    test_task034_linux_host()
    test_ac4_remove_existing_flag_no_rebuild_no_drift()
    test_ac5a_docker_all_fail()
    test_ac5b_ps_ok_inspect_fails()
    test_ac5c_ps_inspect_ok_tag_fails()
    test_ac5d_ps_inspect_ok_ref_inspect_fails()
    test_ac6_multiple_containers_uses_first()
    test_ac8_comment_present()
    test_learning_config_format()
    test_learning_strict_parser_no_injection()
    test_learning_init_interactive()
    test_learning_init_mkdir_offer()
    test_learning_init_reinit_path()
    test_learning_default_off_no_config()
    test_learning_learn_without_init()
    test_render_devcontainer_with_mounts_learning()
    test_learning_dispatch_no_docker_required()
    test_learning_capture_confirm_flow()
    test_learning_capture_eof_cancel()
    test_learning_capture_confirm_no()
    test_learning_public_mode_push_prompt()
    test_learning_public_mode_git_failure_survives()
    test_learning_private_mode_no_git()
    test_learning_marker_blocks_capture()
    test_learning_marker_walk_stops_at_home()
    test_learning_home_unset_fails_safe()
    test_learning_help_lists_commands()
    test_learning_banner_with_optins()
    test_learning_chmod_600_verified()
    test_learning_helpers_exist()
    test_learning_entry_path_composition()
    test_learning_format_entry()
    test_learning_commit_message()
    test_learning_config_path_helper()
    test_learning_code_check_clean()
    test_learning_short_marker_blocks()
    test_learning_exclude_creates_marker()
    test_learning_include_removes_marker()
    test_learning_exclude_refuses_in_home()
    test_learning_help_mentions_exclude_include()
    test_learning_help_says_host_only()
    test_learning_bare_learn_usage_says_host_only()
    test_learning_banner_state_three_way()
    test_learning_banner_parent_shell_load()
    test_vibe_copy_stdin_roundtrip()
    test_vibe_copy_file_arg_roundtrip()
    test_vibe_copy_scratch_file_written()
    test_vibe_copy_empty_input_stdin()
    test_vibe_copy_warn_at_8kib_plus_one()
    test_vibe_copy_refuse_at_1mib_plus_one()
    test_vibe_copy_refuses_two_args()
    test_vibe_copy_refuses_missing_file()
    test_vibe_copy_tty_absent_note()
    test_vibe_copy_scratch_failure_exits_1()
    test_c_slash_command_synced()
    test_c_slash_command_body_matches_spec()
    test_dockerfile_installs_vibe_copy()
    test_vibe_copy_watcher_noop_on_non_darwin()
    test_vibe_copy_watcher_polling_detects_change()
    test_c_preserves_user_commands()
    test_c_agents_not_touched_by_retirement()
    test_vibe_path_prefix_isolation()
    test_vibe_exit_code_propagation()
    test_task007_t1_web_research_md_exists_and_complete()
    test_task007_t2_dockerfile_copy_canonical()
    test_task007_t3_install_basics_one_fragment()
    test_task007_t4_create_from_scratch()
    test_task007_t5_idempotency()
    test_task007_t6_user_content_preserved()
    test_task007_t7_empty_source_cleanup()
    test_task007_t8_missing_source_directory()
    test_task007_t9_posix_byte_order_sort()
    test_task007_t10_agents_and_commands_still_work()
    test_task007_t11_write_env_hint_coexistence()
    test_task007_t12_fragment_removal_and_separation()
    test_task007_t13_absent_source_with_preexisting_block()
    test_task007_t14_ssh_discipline_md_exists_and_complete()
    test_learning_capture_confirm_yes_word()
    test_learning_capture_confirm_uppercase_y()
    test_learning_capture_confirm_uppercase_yes()
    test_learnings_md_fragment_present()
    test_task008_ac3_block_scoping()
    test_task008_ac11_direct_read()
    test_clipboard_drain_on_exit()
    test_task009_guard_fs_exists()
    test_task009_guard_fs_ask_fixtures()
    test_task009_guard_fs_non_learnings_fixtures()
    test_task009_guard_bash_learnings_write_fixtures()
    test_task009_guard_bash_learnings_read_fixtures()
    test_task009_guard_bash_gitpush_and_block_beats_ask()
    test_task009_settings_json_updated()
    test_task009_dockerfile_updated()
    test_task009_learn_md_exists()
    test_task009_learn_hook_md_exists()
    test_learn_docs_no_host_stage_all_footgun()
    test_task009_readme_updated()
    test_task009_code_check_clean()
    test_task009_hardening_notebookedit_not_in_matcher()
    test_zotero_guard_deny_fixtures()
    test_zotero_guard_silent_without_mount()
    test_zotero_guard_neighbour_paths_silent()
    test_zotero_guard_bash_idioms()
    test_zotero_guard_learnings_unregressed()
    test_codex_guard_fs_deny()
    test_codex_guard_bash_idioms()
    test_task009_hardening_guard_bash_set_euo()
    test_task009_hardening_guard_fs_realpath_m()
    test_task013_vs_md_intelligent_stopping()
    test_task013_vs_md_max_iter_flag()
    test_task013_no_hardcoded_cap_string()
    test_check_sp_current_exists_and_executable()
    test_check_sp_current_offline_silent()
    test_check_sp_current_fixture_no_drift()
    test_check_sp_current_fixture_missing_skill()
    test_check_sp_current_fixture_extra_skill()
    test_check_sp_current_fixture_nonexistent_errors()
    test_check_sp_current_unknown_arg_errors()
    test_check_sp_current_wired_into_container_start()
    test_sp_md_present_and_complete()
    test_sp_md_referenced_from_readme()
    test_skipped_marker_round_trip()
    test_skipped_marker_trailing_slash()
    test_skipped_marker_symlink_path()
    test_skipped_marker_writes_canonical()
    test_skipped_marker_unrelated_path_rejected()
    test_skipped_marker_back_compat_literal()
    test_check_numbering_exists_and_executable()
    test_check_numbering_silent_on_clean()
    test_check_numbering_silent_on_lettered_only()
    test_check_numbering_warns_on_mixed()
    test_check_numbering_ignores_code_fences()
    test_check_numbering_handles_missing_transcript()
    test_copy_last_block_exists_and_executable()
    test_copy_last_block_single_block()
    test_copy_last_block_language_tag()
    test_copy_last_block_multiple_blocks_last_wins()
    test_copy_last_block_no_fence_no_write()
    test_copy_last_block_no_marker_silent()
    test_copy_last_block_multiline_preserved()
    test_copy_last_block_empty_stdin()
    test_numbering_hook_readme_present()
    test_vss_md_exists_with_frontmatter()
    test_vss_md_hard_escalate_sentinels()
    test_vss_md_audit_trail_and_push_policy()
    test_todo_changelog_split()
    test_project_hygiene_fragment()
    test_install_extras_ensures_project_gitignore()
    test_feedback_auto_promote_fragment()
    test_vs_md_plain_techy_verbosity_flags()
    test_fable_subagents_flag_docs()
    test_vs_md_panel_flag()
    test_vs_md_multi_task_archive_convention()
    test_vsss_md_inherits_escalate_and_budget()
    test_vsss_persist_until_complete()
    test_vsss_fromto_format()
    test_wide_mode()
    test_install_extras_syncs_hooks()
    test_conversation_history_fragment()
    test_install_extras_ssh_discipline_opt_in()
    test_ssh_marker_fail_closed()
    test_extras_invocations_isolated()
    test_task012_review_due_banner()
    test_brain2_zotero_source_resolution()
    test_render_devcontainer_with_mounts()
    test_op_mcp_addhost_injection()
    test_build_override_config_brain2_and_zotero()
    test_install_extras_brain2_md_gated()
    test_install_extras_brain2_skills_synced()
    test_brain2_md_fragment_content()
    test_task010_smart_capture()
    test_contributor_onboarding_artifacts()

    # task_017 AC1-AC7: shared-repos
    test_task017_ac2_shared_repos_parse_valid()
    test_task017_ac2_shared_repos_parse_default_mode()
    test_task017_ac2_shared_repos_parse_comments_blanks()
    test_task017_ac2_shared_repos_parse_bad_slug()
    test_task017_ac2_shared_repos_parse_bad_mode()
    test_task017_ac2_shared_repos_parse_extra_content()
    test_task017_ac2_shared_repos_parse_missing_file()
    test_task017_ac2_shared_repos_parse_injection_strings()
    test_task017_ac2_shared_repos_parse_dot_prefix_basename_rejected()
    test_task017_ac2_repos_registry_lookup_valid()
    test_task017_ac2_repos_registry_lookup_missing_file()
    test_task017_ac2_repos_registry_lookup_bad_slug()
    test_task017_ac2_repos_registry_lookup_malformed_entry()
    test_task017_ac2_repos_registry_lookup_quote_in_path()
    test_task017_ac2_repos_registry_lookup_relative_path()
    test_task017_ac2_shared_repo_env_name_valid()
    test_task017_ac2_shared_repo_env_name_sanitisation()
    test_task017_ac2_shared_repo_env_name_collision()
    test_task017_ac2_shared_repo_ensure_signals_creates_sidecar()
    test_task017_ac2_shared_repo_ensure_signals_adds_gitignore()
    test_task017_ac2_shared_repo_ensure_signals_idempotent()
    test_task017_ac2_shared_repo_ensure_signals_unwritable_dir()
    test_task017_ac6_ensure_project_gitignore_has_vibe_signals()
    test_task017_ac1_repos_dispatch_before_parse_vibe_args()

    # task_017 Cycle 1 delta (sonnet Tester): scan state machine, ack
    # exact-pair semantics, fixed-string lookup regressions, override-JSON
    # two-bind shape, manifest filter, header case arms.
    test_task017_delta_scan_m_full_valid_chain()
    test_task017_delta_scan_n_never_registered_is_silent()
    test_task017_delta_scan_u_unacked_no_sidecar_writes()
    test_task017_delta_scan_b_path_missing()
    test_task017_delta_scan_b_token_absent()
    test_task017_delta_scan_b_sidecar_unwritable()
    test_task017_delta_scan_b_reserved_dot_prefix_basename()
    test_task017_delta_scan_b_basename_collision()
    test_task017_delta_ack_exact_pair_semantics()
    test_task017_delta_ack_idempotent_and_chmod_600()
    test_task017_delta_fixedstring_repos_registry_lookup_regex_danger()
    test_task017_delta_fixedstring_lookup_token_regex_danger()
    test_task017_delta_fixedstring_decl_remove_prefix_discipline()
    test_task017_delta_override_config_two_binds_when_acked()
    test_task017_delta_override_config_no_binds_when_unacked()
    test_task017_delta_manifest_lines_mixed_tags()
    test_task017_delta_header_case_arms_present()
    test_task017_c2_lock_acquire_writes_meta_and_holder_reads_digits()
    test_task017_c2_lock_contend_live_holder_refused_and_not_reclaimed()
    test_task017_c2_lock_stale_reclaim_dead_holder_succeeds()
    test_task017_c2_lock_release_matching_owner_removes_lock()
    test_task017_c2_lock_release_wrong_project_refused_intact()
    test_task017_c2_lock_release_wrong_pid_refused_intact()
    test_task017_c2_lock_torn_meta_never_stolen_no_crash()
    test_task017_c2_rw_free_lock_grants_rw()
    test_task017_c2_rw_contended_falls_back_ro_with_warning()
    test_task017_c2_ro_declared_never_acquires_lock()
    test_task017_c2_declaration_set_mode_flips_ro_to_rw()
    test_task017_c2_declaration_set_mode_rejects_bad_mode()
    test_task017_c2_exit_dispatcher_survives_refusing_hook()
    test_task017_c2_trap_dash_p_shows_single_dispatcher()
    test_task017_c2_no_raw_exit_trap_outside_dispatcher()
    test_task017_c2_clipboard_and_learn_tempfile_migrated_to_hooks()
    test_task017_c2_mode_coherence_rw_manifest_and_override_agree()
    test_task017_c2_repos_add_rw_flag_cli_level()

    test_task017_c3_repo_md_shape()
    test_task017_c3_statusline_structural_unchanged()
    test_task017_c3_statusline_no_signals_byte_identical()
    test_task017_c3_statusline_rw_segment_present_when_holder_and_requested()
    test_task017_c3_statusline_rw_segment_absent_when_not_holder()
    test_task017_c3_statusline_rw_segment_absent_when_no_request()
    test_task017_c3_shared_repos_md_shape()
    test_task017_c3_install_extras_shared_repos_md_gated()
    test_task017_c3_repo_claim_documented_flow_runnable()
    test_task017_c3_vibe_project_name_export_plumbing()

    # task_017 Cycle 4 (haiku Tester): credential helper never-widen attack
    # list (AC16), useHttpPath scope + functional setup-git.sh (AC17), export
    # scope + remoteEnv token/twin injection (AC18), invariant text (AC19).
    test_task017_c4_ac16_project_slug_exact_match_serves_project_token()
    test_task017_c4_ac16_shared_slug_match_with_valid_twin_serves_shared_token()
    test_task017_c4_ac16_unknown_repo_serves_nothing()
    test_task017_c4_ac16_nopath_no_shared_tokens_serves_project_token_compat()
    test_task017_c4_ac16_nopath_shared_tokens_configured_serves_nothing()
    test_task017_c4_ac16_dot_git_suffix_shared_match()
    test_task017_c4_ac16_subdir_suffix_shared_match()
    test_task017_c4_ac16_trailing_slash_only_unmatched_serves_nothing()
    test_task017_c4_ac16_trailing_slash_project_slug_still_matches()
    test_task017_c4_ac16_case_difference_project_slug_never_matches()
    test_task017_c4_ac16_traversal_segments_serve_nothing()
    test_task017_c4_ac16_embedded_control_char_serves_nothing()
    test_task017_c4_ac16_injection_string_serves_nothing_and_does_not_execute()
    test_task017_c4_ac16_sanitisation_collision_twin_mismatch_serves_nothing()
    test_task017_c4_ac16_sanitisation_collision_twin_match_serves_correct_token()
    test_task017_c4_ac16_twin_unset_serves_nothing_even_with_token_set()
    test_task017_c4_ac16_non_get_operation_serves_nothing()
    test_task017_c4_ac16_non_github_host_serves_nothing()
    test_task017_c4_ac16_lookalike_subdomain_host_serves_nothing()
    test_task017_c4_ac16_http_not_https_serves_nothing()
    test_task017_c4_ac16_empty_shared_token_never_served()
    test_task017_c4_ac16_never_widen_attack_battery()
    test_task017_c4_ac17_usehttppath_same_scope_as_helper_registration()
    test_task017_c4_ac17_setup_git_functional_in_sandbox_home()
    test_setup_git_strips_host_credential_helpers()
    test_task017_c4_ac18_top_level_exports_outside_build_override_config()
    test_task017_c4_ac18_remoteenv_shared_token_and_twin_injection()
    test_task017_c4_ac19_claude_md_invariant_text_amended()
    test_task017_c4_ac19_readme_security_section_consistent()

    # task_019 (haiku Tester): regrettable-content guard — ACs 1–17 covering
    # scanner (BLOCK/WARN tiers, secret patterns, PII rules), git hooks (staged/
    # message/push), override + allowlist + opt-out semantics, install wiring,
    # vibe audit history + staged, integration end-to-end.
    test_task019_ac1_staged_ghp_token_blocks()
    test_task019_ac2_message_private_key_blocks()
    test_task019_ac3_staged_rfc1918_ip_warns()
    test_task019_ac4_clean_diff_passes()
    test_task019_ac5_override_bypasses_and_logs()
    test_task019_ac6_allowlist_suppresses_finding()
    test_task019_ac7_guard_off_marker_skips_scan()
    test_task019_ac8_install_hooks()
    test_task019_ac9_audit_history_finds_deleted_secret()
    test_task019_ac10_real_hooks_block_commit()
    test_task019_ac11_coauthored_by_trailer_clean()
    test_task019_ac13_shellcheck_passes()
    test_task019_ac15_content_guard_md_exists()
    test_workspace_is_the_repo_fragment()
    test_task028_fragment_merges_and_fable_grant()
    test_task019_ac16_audit_history_reports_warn_pii()
    test_task019_ac17_new_branch_push_blocks_only_block_tier()
    test_prepush_no_walk_ignores_already_pushed_history()

    # task_021: commit-identity guard — scanner --identity mode, pre-commit
    # wiring, and the audit identities pass (root cause of the 2026-07-17
    # cross-org email exposure: setup-git.sh inherited the host's real email
    # and nothing checked it).
    test_task021_ac1_identity_mode_warns_on_real_email()
    test_task021_ac2_precommit_warns_on_real_email_identity()
    test_task021_ac3_audit_history_reports_identities()

    test_task020_ac1_default_opted_out()
    test_task020_ac2_global_auto_opts_in()
    test_task020_ac3_untracked_marker_opts_in()
    test_task020_ac4_committed_marker_refused()
    test_task020_ac6_non_git_workspace_refused()
    test_task020_ac5_cred_load_gated()

    # task_022: scanner match-primitive swap (bash-native [[ =~ ]], no
    # per-line subprocess forks) + --messages-stdin single-pass message scan
    # + _audit_history pass-2 rewrite. Fidelity (byte-identical findings) is
    # the security boundary; AC1 (real-history slice) and AC4 (60s timing)
    # are one-offs in the Tester's log, not permanent tests.
    test_task022_ac2_corpus_message_mode()
    test_task022_ac2_corpus_blob_stdin_mode()
    test_task022_ac2_corpus_staged_mode()
    test_task022_ac2_corpus_range_block_tier_only()
    test_task022_ac2_clean_block_no_crash()
    test_task022_ac2_allowlist_suppression()
    test_task022_ac3_messages_stdin_parity_and_attribution()
    test_task022_ac5_messages_stdin_malformed_inputs()
    test_task022_ac5_exit_codes_all_modes()
    test_task022_ac6_override_and_optout_new_primitives()
    test_task022_ac7_no_bash4_constructs()
    test_task022_ac7_no_perline_forks_in_hot_path_functions()
    test_task023_ac1_ere_allowlist_regression_with_pathwarn_lines_interspersed()
    test_task023_ac1_pathwarn_prefix_whitespace_tolerant()
    test_task023_ac2_staged_suppression_matching_vs_nonmatching()
    test_task023_ac2_nested_path_glob_crosses_slash()
    test_task023_ac2_empty_glob_no_crash_no_matchall()
    test_task023_ac3_block_fires_staged_under_pathwarn()
    test_task023_ac3_block_fires_range_under_pathwarn()
    test_task023_ac3b_no_ere_double_parse_fullline_literal()
    test_task023_ac3b_no_ere_double_parse_stripped_prefix_literal()
    test_task023_ac3c_range_idempotent_with_and_without_pathwarn()
    test_task023_ac4_message_mode_unaffected_by_pathwarn()
    test_task023_ac4_blob_stdin_unaffected_by_pathwarn()
    test_task023_ac4_messages_stdin_unaffected_by_pathwarn()
    test_task023_ac4_identity_unaffected_by_pathwarn()
    test_task023_ac5_self_clean_fixture_simulation()
    test_task023_ac7_pathwarn_functions_no_forks()
    test_task023_ac7_scan_diff_stream_still_shape_clean()
    test_task023_pathwarn_star_repo_wide_accepted()
    test_task023_glob_metachar_question_mark_semantics()

    # task_024 (sonnet Tester): hunk-aware diff parsing in scan_diff_stream
    # (--staged/--range) and scan_blob_stdin (--blob-stdin) — closes the
    # added-line header-spoof hole (AC1 skip-state, AC2 tier/file-flip, AC3
    # spoofed-content-scanned + forged-budget probe, AC3b suppressBlankEmpty
    # zero-byte context exploit, AC4 deleted/added two-line dance, AC5 real-
    # header corpus freeze, AC7 U3 context, AC8 malformed-@@ fail-safe +
    # no-fork, AC10 TODO/CHANGELOG bookkeeping). AC6's full-history
    # objective-oracle differential and AC5's spoof-free differential vs the
    # OLD scanner are one-offs in the Tester's log only.
    test_task024_ac1_spoof_neutralised_skip_state_staged()
    test_task024_ac1_spoof_neutralised_skip_state_range()
    test_task024_ac2_spoof_neutralised_tier_file_flip()
    test_task024_ac3_spoofed_content_scanned_staged()
    test_task024_ac3_spoofed_content_scanned_blob_stdin()
    test_task024_ac3b_zero_byte_context_line_suppressblankempty()
    test_task024_ac4_deleted_line_forgery_two_line_dance()
    test_task024_ac5_real_headers_corpus_frozen_findings()
    test_task024_ac7_context_lines_u3_handled_blob_stdin()
    test_task024_ac8_malformed_hunk_header_failsafe()
    test_task024_ac8_new_hunk_logic_no_forks_in_scan_blob_stdin()
    test_task024_ac10_changelog_entry_present()
    test_task024_ac10_todo_hardening_item_ticked()

    # task_026 (haiku Tester): `vibe pat [repo]` subcommand for PAT rotation +
    # launch-time 401 auto-reprompt (rotate_token, stored_token_rejected,
    # maybe_reprompt_stored_token, subcommand parsing, arg validation, help
    # text, README/MANUAL-TESTS docs)
    test_task026_ac1_arg_parsing_too_many()
    test_task026_ac1_arg_parsing_invalid_slug()
    test_task026_ac1_arg_parsing_help()
    test_task026_ac2_token_overwrite_existing()
    test_task026_ac3_empty_input_eof()
    test_task026_ac3_empty_input_newline()
    test_task026_ac4_auto_detect_repo_no_git()
    test_task026_ac4_auto_detect_repo_with_git()
    test_task026_ac5_stored_token_rejected_401()
    test_task026_ac5_stored_token_rejected_200()
    test_task026_ac5_stored_token_rejected_404_000_exit()
    test_task026_ac6_curl_arg_logging()
    test_task026_ac7_no_token_in_output()
    test_task026_ac8_maybe_reprompt_vibe_pat_check_zero()
    test_task026_ac8_maybe_reprompt_empty_token()
    test_task026_ac8_maybe_reprompt_rejected()
    test_task026_ac8_maybe_reprompt_not_rejected()
    test_task026_ac8_maybe_reprompt_placement()
    test_task026_ac9_help_mentions_pat()
    test_task026_ac9_regression_gate()
    test_task026_ac10_readme_documents_pat()
    test_task026_ac10_manual_tests_documents_pat()
    test_task026_c2_maybe_reprompt_real_setup_token_survives_closed_stdin()
    test_task026_c2_maybe_reprompt_invalid_slug_never_probes()
    test_task026_c2_pat_no_arg_refuses_invalid_detected_slug()
    test_task026_c2_rotate_token_rejects_bad_charset()

    # task_027: detect_github_repo dotted-repo fix + brain2 vibe-operation note
    test_task027_ac1_dotted_repo_https_with_git()
    test_task027_ac1_dotted_repo_https_no_git()
    test_task027_ac1_ssh_format_with_git()
    test_task027_ac1_ssh_protocol_with_git()
    test_task027_ac1_https_regression_standard_repo()
    test_task027_ac1_trailing_slash()
    test_task027_ac1_double_git_suffix()
    test_task027_ac2_no_remote()
    test_task027_ac2_non_github_remote()
    test_task027_ac2_invalid_slug()
    test_task027_ac3_brain2_creates_file_with_content()
    test_task027_ac4_idempotence_preserves_user_content()
    test_task027_ac5_fail_soft_vibe_brain2_path_off()
    test_task027_ac5_fail_soft_nonexistent_dir()
    test_task027_ac5_fail_soft_unwritable_meta()
    test_task027_ac6_anchor_placement()
    test_task027_ac7_vibe_cli_fragment_exists()
    test_task027_ac7_vibe_cli_in_glob_not_manifest()
    test_task027_ac9_readme_mentions_vibe_operation()
    test_task027_ac9_manual_tests_mentions_vibe_operation()
    test_task027_ac10_no_secrets_in_note()

    # task_028: init-firewall self-heal — retry the GitHub meta fetch, and
    # reset default policies after the flush so a closed container can rebuild
    # its own allowlist in place instead of re-failing forever.
    test_task028_ac1_source_only_no_side_effects()
    test_task028_ac2_retries_then_succeeds()
    test_task028_ac3_all_attempts_fail_returns_nonzero()
    test_gh_meta_rate_limit_and_cache_fallback()
    test_task028_ac4_no_needless_retry_on_first_success()
    test_task028_ac5_unusable_body_is_retried()
    test_task028_ac6_empty_body_is_retried()
    test_task028_ac7_fetch_has_timeouts()
    test_task028_ac8_policy_reset_after_flush()
    test_task028_ac9_still_locks_down_at_the_end()
    test_task028_ac10_changelog_entry_present()
    test_task029_default_patience()
    test_host_internal_resolves_ipv4()
    test_task030_mount_drift()
    test_task031_terminal_restore_and_exit_note()
    test_task014_ac1_sha1_helper()
    test_task014_ac2_bind_path_helper()
    test_task014_ac3_mkdir_before_up_static()
    test_task014_ac4_override_always_exists()
    test_task014_ac5_compose_with_learnings()
    test_task014_ac6_learning_config_absent()
    test_task014_ac6_learning_disabled()
    test_task014_ac6_no_learn_marker()
    test_task014_ac7_mount_order()
    test_task014_ac8_hash_determinism()
    test_task014_bind_dir_created()
    test_task014_ac14_no_cksum_in_builder()
    test_task014_projects_bind_mount_drift()

    # task_035: harness hygiene lints (smoke/checks_12_harness_lints.py)
    test_harness_spawns_never_inherit_stdin()
    test_harness_survives_open_stdin()
    test_no_fixed_sha_baselines()
    test_claude_md_testing_sentinels()
    test_gitignore_managed_block_and_site_gitignore()

    # task_036: /vs --spec-first flag documentation and checkpoint mechanics
    test_spec_first_flag_docs()
    # task_039's /review doc tests were defined but never registered here, so
    # they had never run; task_043 wires the gemini slot and registers both.
    test_review_command_docs()
    test_ask_command_docs()
    test_codex_container_plumbing()
    test_codex_mount_drift()
    test_codex_extra_domains()
    test_gemini_slot_wiring()
    test_codex_switch_docs()

    # task_037: /vs --TDD flag documentation and red-first trail mechanics
    test_tdd_flag_docs()

    # task_040: language-profile mechanism (`vibe --profile <name>`) + python
    test_profiles_ac2_base_dockerfile_and_devcontainer_json_untouched()
    test_profiles_ac3_help_lists_profile_flag()
    test_profiles_ac4_resolve_profile_flag_rung()
    test_profiles_ac4_resolve_profile_vibeprofile_file_rung()
    test_profiles_ac4_resolve_profile_vibe_profile_env_rung()
    test_profiles_ac4_resolve_profile_full_ladder_flag_wins()
    test_profiles_ac4_resolve_profile_none_at_each_rung()
    test_profiles_ac4_resolve_profile_trimming()
    test_profiles_ac5_profile_dir_shipped()
    test_profiles_ac5_profile_dir_custom()
    test_profiles_ac5_profile_dir_unknown_exits_1()
    test_profiles_ac5_profile_dir_shipped_beats_custom()
    test_profiles_ac6_stale_marker_missing()
    test_profiles_ac6_stale_file_newer_than_marker()
    test_profiles_ac6_stale_base_rebuilt_true()
    test_profiles_ac6_not_stale()
    test_profiles_ac7_base_is_stale_prunes_profiles()
    test_profiles_ac7_base_is_stale_when_dockerfile_newer()
    test_profiles_ac8_render_devcontainer_image_tag()
    test_profiles_ac9_python_dockerfile_literals()
    test_profiles_ac10_suggestion_fires_once_and_marks()
    test_profiles_ac10_suggestion_silent_with_no_python_files()
    test_profiles_ac10_suggestion_recognises_requirements_txt()
    test_profiles_ac11_launch_path_structure()
    test_profiles_ac12_docs()
    test_profiles_ac13_vibe_profile_gitignored()

    # task_041: per-project extra firewall domains
    test_extra_domains_ac1_untracked_file_is_read()
    test_extra_domains_ac2_config_fallback()
    test_extra_domains_ac3_file_wins_over_config()
    test_extra_domains_ac4_comments_and_blanks_ignored()
    test_extra_domains_ac5_committed_file_refused()
    test_extra_domains_ac6_non_git_workspace_refused()
    test_extra_domains_ac7_invalid_hostnames_dropped()
    test_extra_domains_ac7_valid_hostnames_accepted()
    test_extra_domains_ac7_no_shell_evaluation()
    test_extra_domains_ac8_deduped_first_seen_order()
    test_extra_domains_ac9_capped()
    test_extra_domains_ac10_firewall_optional_tier_only()
    test_extra_domains_ac11_firewall_revalidates_argv()
    test_extra_domains_ac11_argv_splits_under_script_ifs()
    test_extra_domains_ac16_crlf_file_is_accepted()
    test_extra_domains_ac16_firewall_strips_cr()
    test_extra_domains_ac17_source_attribution()
    test_extra_domains_ac17_call_site_pattern_under_set_u()
    test_extra_domains_ac17_header_never_unbound()
    test_extra_domains_ac17_launcher_uses_the_wrapper()
    test_extra_domains_ac18_drift_comparator()
    test_extra_domains_ac18_drift_wired_into_launch()
    test_extra_domains_ac12_shipped_loop_unchanged()
    test_extra_domains_ac13_devcontainer_plumbing()
    test_extra_domains_ac14_launcher_exports()
    test_extra_domains_ac15_docs()
    test_refresh_ac1_ac2_ac6_script_shape()
    test_refresh_ac3_ac4_state_file_written()
    test_refresh_ac5_dockerfile_and_sudoers()
    test_refresh_ac7_ac8_resolve_and_add()
    test_refresh_ac7_rejects_malformed_dns_answer()
    test_refresh_ac13_cap()
    test_refresh_ac9_no_state_file()
    test_refresh_ac10_missing_ipset()
    test_refresh_ac11_ac12_exit_contract()
    test_refresh_ac14_fragment_content()
    test_refresh_ac15_fragment_gated_on_extra_domains()
    test_refresh_ac17_state_file_provenance()
    test_refresh_ac18_numeric_env_validated()
    test_refresh_ac16_docs()
    test_delegate_astra_contract()
    test_delegate_failures()
    test_delegate_claude_routes()
    test_delegate_review_policy()
    test_delegate_ask_policy_and_argv()
    test_codex_dir_mode_warning()
    test_codex_registry_gates()
    test_codex_mount_drift_with_desired_source()
    test_codex_allow_subcommand()
    test_codex_deny_subcommand()
    test_codex_list_subcommand()
    test_codex_usage_and_help()
    test_codex_allow_docs()

    # task_052: delegate usage ledger and /budget split (AC6)
    test_delegate_ledger_success_shapes()
    test_delegate_role_billing_and_served_models()
    test_delegate_ledger_refusals_append_nothing()
    test_delegate_ledger_failure_shapes()
    test_delegate_ledger_no_payload_or_ids()
    test_delegate_ledger_fs_safety()
    test_delegate_ledger_docs_and_gitignore()
    test_delegate_ledger_astra_review_hardening()

    # task_046: Codex system policy layer, guard adapter, liveness gate
    test_codex_requirements_toml_ac1()
    test_codex_requirements_toml_citations()
    test_codex_config_toml_ac2()
    test_codex_hooks_json_ac3()
    test_codex_adapter_bash_mode()
    test_codex_adapter_patch_mode()
    test_codex_adapter_failure_modes()
    test_codex_liveness_success()
    test_codex_liveness_ownership_failure()
    test_codex_liveness_failopen_stub_is_caught()
    test_codex_liveness_requirements_failure()
    test_codex_liveness_version_floor()
    test_codex_dockerfile_ac6()
    test_codex_docs_ac7_ac8()

    # task_047: $vs/$vss/$vsss Codex skills + vibe-delegate role dispatch
    test_codex_skill_frontmatter_ac1()
    test_codex_skills_dockerfile_ac2()
    test_delegate_role_refusals_ac3()
    test_delegate_role_golden_astra_ac4()
    test_delegate_role_golden_claude_ac4()
    test_delegate_role_readonly_no_dash_c()
    test_delegate_role_write_roles_use_cwd()
    test_delegate_role_status_ac5()
    test_codex_commands_running_under_codex_ac6()
    test_codex_docs_ac7()

    # task_048: codex-supervisor as an app-server client (offline against a
    # stub codex app-server; smoke/checks_19_codex_supervisor.py)
    run_supervisor_tests([
        test_codex_supervisor_rewrites_table,
        test_codex_supervisor_prefix_rewrite_cli,
        test_codex_supervisor_handshake_argv_env,
        test_codex_supervisor_usage_errors_no_spawn,
        test_codex_supervisor_relative_cwd_exit2_no_spawn,
        test_codex_supervisor_missing_codex_home_exit2_no_spawn,
        test_codex_supervisor_normal_completion,
        test_codex_supervisor_continue_then_exit,
        test_codex_supervisor_quota_known_resets_at,
        test_codex_supervisor_quota_blind_backoff,
        test_codex_supervisor_transient_429_backoff,
        test_codex_supervisor_turn_failure_retries_same_text,
        test_codex_supervisor_session_budget_exceeded_exit1,
        test_codex_supervisor_interrupted_exit1,
        test_codex_supervisor_approval_request_answered,
        test_codex_supervisor_sigterm_then_resume,
        test_codex_supervisor_prompthash_mismatch_and_new_run,
        test_codex_supervisor_ceiling_max_turns,
        test_codex_supervisor_ceiling_max_quota_waits,
        test_codex_supervisor_ceiling_max_wall_seconds_during_quota_wait,
        test_codex_supervisor_status_with_and_without_state,
        test_codex_supervisor_dockerfile_lines,
        test_codex_supervisor_vsss_md_exit_section,
        test_codex_supervisor_readme_mentions,
        test_codex_supervisor_plan_d7_methods,

        # task_048 CYCLE 2: amended AC4/AC6/AC7 (resume semantics + terminal
        # state, wall deadline while awaiting a turn, waits capped by the
        # wall budget, the turnFailures gate + --max-* >= 1, an outstanding
        # wait honoured on resume). Appended after the cycle-1 block above,
        # which is frozen and unchanged.
        test_codex_supervisor_c2_terminal_state_no_spawn,
        test_codex_supervisor_c2_terminal_state_new_run_starts_fresh,
        test_codex_supervisor_c2_resume_after_sigterm_sends_continue,
        test_codex_supervisor_c2_resume_never_started_sends_rewritten_prompt,
        test_codex_supervisor_c2_wall_deadline_during_turn_sends_interrupt,
        test_codex_supervisor_c2_quota_wait_capped_by_wall_budget,
        test_codex_supervisor_c2_transient_wait_capped_by_wall_budget,
        test_codex_supervisor_c2_turn_failures_gate_exit1_then_exit3_on_resume,
        test_codex_supervisor_c2_max_flags_zero_exit2_no_spawn,
        test_codex_supervisor_c2_outstanding_wait_honoured_then_resumes,
        test_codex_supervisor_c2_outstanding_wait_exceeds_deadline_exit3_no_spawn,

        # task_048 CYCLE 4: AC4/AC5/AC7 amended again after the reviewer's
        # second pass (rewritten prompt sent exactly once per thread across
        # all retry paths; the wall deadline bounds outstanding requests
        # too, not just the wait for a turn's completion; a fresh
        # rateLimits snapshot is merged into lastRateLimits field-wise on
        # every run, including a resume, so a stale persisted value never
        # wins). Appended after the cycle-2 block above, which is frozen
        # and unchanged.
        test_codex_supervisor_c4_quota_before_completion_then_success_continue_text,
        test_codex_supervisor_c4_transient_before_completion_then_success_continue_text,
        test_codex_supervisor_c4_failed_turn_before_completion_then_success_continue_text,
        test_codex_supervisor_c4_wall_deadline_turn_start_never_answers,
        test_codex_supervisor_c4_wall_deadline_thread_start_never_answers,
        test_codex_supervisor_c4_stale_lastratelimits_merged_with_fresh_snapshot,
    ])

    # task_049: `vibe --agent codex` — launcher flag/.vibe/agent/VIBE_AGENT
    # precedence, the login-mount gate, launch_codex/launch_codex_plain via
    # root-owned codex-entry.sh behind codex-guard-liveness, the agent header
    # line, and docs (README/MANUAL-TESTS/plan). Appended after the task_048
    # cycle-4 block above, which is frozen and unchanged.
    test_agent_resolve_precedence_matrix()
    test_agent_parser_errors_no_devcontainer_call()
    test_agent_help_mentions_flag()
    test_agent_codex_argv_granted()
    test_agent_codex_argv_denied()
    test_agent_claude_argv_default_and_flag()
    test_launch_codex_source_shape()
    test_launch_claude_unchanged_vs_head()
    test_terminal_color_env_reaches_container()
    test_codex_entry_offline_refusals_and_success()
    test_codex_entry_no_dangerously_no_dash_c()
    test_dockerfile_codex_entry_copy_and_chmod()
    test_liveness_checks_codex_entry_ownership()
    test_gitignore_and_managed_block_have_vibe_agent()
    test_readme_codex_led_sessions_section()
    test_manual_tests_55_codex_led_block()
    test_codex_integration_plan_item7_delivered()

    # task_050: `codex-panel run --n <N> [--verify] [--out <dir>]` — N
    # independent tool-less `codex exec` reviewers for `/vs --panel` under
    # Codex. Appended after the task_049 block above, which is frozen and
    # unchanged.
    test_codex_panel_usage_exit2_zero_calls()
    test_codex_panel_readiness_failure_exactly_two_probes()
    test_codex_panel_complete_run_exactly_2_plus_n()
    test_codex_panel_incomplete_panel_exit1()
    test_codex_panel_argv_pin_against_delegate_golden()
    test_codex_panel_cwds_distinct_outside_repo_and_removed()
    test_codex_panel_stdin_isolation()
    test_codex_panel_concurrency_overlap()
    test_codex_panel_collection_shape_and_tally()
    test_codex_panel_verify_own_only()
    test_codex_panel_verify_foreign_nonce_found()
    test_codex_panel_verify_rollout_not_found()
    test_codex_panel_verify_rollout_id_variant()
    test_codex_panel_verify_compressed_rollout()
    test_codex_panel_no_writes_under_repo()
    test_codex_panel_env_never_forwards_secrets()
    test_codex_panel_docs_strings()
    test_codex_panel_dockerfile_copy_and_chmod()

    # task_051: `$vs`/`$vss`/`$vsss` alias for Claude Code — CLAUDE.md
    # fragment (dollar-prefix.md) synced by install-claude-extras.sh like any
    # other fragment, plus a one-line alias note in each of vs.md/vss.md/
    # vsss.md. Appended after the task_050 block above, which is frozen and
    # unchanged.
    test_task051_ac2_dollar_prefix_synced_like_web_research()
    test_dollar_prefix_fragment_and_aliases()

    # task_053: `/vs` leading-space pass-through in Codex's own terminal +
    # managed UserPromptSubmit hook (codex-prompt-prefix). Appended after the
    # task_051 block above, which is frozen and unchanged.
    test_codex_prompt_prefix_matches_ac5()
    test_codex_prompt_prefix_non_matches_ac5()
    test_codex_prompt_prefix_script_shape_ac5()
    test_codex_liveness_hooks_hardened_both_commands_ac5()
    test_codex_liveness_ownership_prompt_prefix_ac5()
    test_codex_prompt_prefix_dockerfile_ac5()
    test_codex_skill_leading_space_docs_ac5()
    test_codex_readme_prompt_prefix_ac5()
    test_codex_integration_plan_prompt_prefix_ac5()
    test_manual_tests_55_leading_space_vs_ac5()

    # review-fixes-2026-09-12 wave0: items 27 (check()-half)/28/29/30 —
    # harness-robustness guards so a bare assert/subscript/communicate()
    # timeout in the smoke suite itself reports via check() instead of
    # aborting the whole run. Appended after the task_053 block above, which
    # is frozen and unchanged.
    test_wave0_no_bare_assert_in_hardened_smoke_files()
    test_wave0_checks27_communicate_calls_guarded()
    test_wave0_item28_absent_probe_survives_ambient_task_ref()
    test_wave0_supervisor_state_reads_no_bare_double_subscript()

    # review-fixes-2026-09-12 wave3b: item 27 (platform-skip half) — the
    # ~55 supervisor tests above are wired through run_supervisor_tests(),
    # which skips them off Linux with a printed notice instead of failing
    # or raising. This proves the gate itself is platform-keyed, not
    # error-keyed. Appended after the wave0 block above, which is frozen
    # and unchanged.
    test_wave3b_item27_supervisor_tests_skip_off_linux_platform_gate()

    # ── review-fixes-2026-09-12: the remaining regression tests ──────────────
    # One call per new test function, grouped by the subsystem whose fix it
    # guards. runner.py calls tests by explicit name (there is no
    # auto-discovery), so a new test that is never listed here silently never
    # runs — which is the same class of defect item 32 was about.
    test_disable_autoupdater_set_for_container()                       # item 6
    test_no_silent_skip_conditionals_in_checks_13_and_17()             # item 32
    test_directory_allows_self_owned_group_or_other_writable_ancestor()  # item 1
    test_storage_no_longer_treats_projects_dir_as_a_container_mount()  # item 2
    test_mac_build_main_guard_survives_spaced_invocation_path()        # item 20
    test_mac_build_transport_surfaces_host_json_failure_body()         # item 22
    test_mac_build_transport_decodes_split_multibyte_utf8_and_still_caps_bytes()  # item 23
    test_lock_busy_is_not_persisted_terminal_and_same_jobid_later_succeeds()      # item 21
    test_create_github_repo_decline_paths_all_return_zero()            # item 3
    test_create_github_repo_caller_tolerates_failure()                 # item 3
    test_vibe_switch_warn_prints_and_returns_zero()                    # item 4
    test_vibe_switch_after_exit_callsites_no_longer_fatal()            # item 4
    test_second_switch_callsite_precedes_auto_resume_loop()            # item 4
    test_vibe_onboard_soft_survives_failing_host_onboarding()          # item 5
    test_vibe_onboard_agent_survives_failing_host_onboarding()         # item 5
    test_onboarding_hard_failure_callsites_unchanged()                 # item 5
    test_resolve_workspace_symlinked_projects_dir_is_canonicalised()   # item 7
    test_codex_allowed_matches_only_the_canonical_registry_path()      # item 7
    test_codex_run_skips_persistent_agent_onboarding()                 # item 8
    test_model_selection_moved_after_lead_agent_resolution()           # item 9
    test_model_and_fable_gates_key_on_lead_agent_not_codex_action()    # item 9
    test_claude_only_flags_refused_for_codex_lead()                    # item 9
    test_new_run_flag_parsing_and_default()                            # item 10
    test_new_run_refused_without_codex_run_action()                    # item 10
    test_new_run_flag_reaches_supervisor_argv()                        # item 10
    test_help_documents_new_run_flag()                                 # item 10
    test_codex_gate_no_longer_suppresses_stderr()                      # item 11
    test_codex_gate_reason_branches()                                  # item 11
    test_codex_auth_file_login_truth_table()                           # item 12
    test_npm_install_only_when_login_still_needed()                    # item 12
    test_onboard_codex_treats_file_login_as_logged_in_without_host_cli()  # item 12
    test_cost_estimate_validation()                                    # item 26
    test_usage_help_names_usage_subcommand()                           # taskandi usage line
    # Items 13-18 drive the real codex-supervisor, so they go through the
    # same platform gate as the rest of the supervisor block; item 19 drives
    # codex-panel, which does not.
    run_supervisor_tests([
        test_codex_supervisor_review13_exit_code_never_a_string,        # item 13
        test_codex_supervisor_review14_stale_resets_at_reread_and_floor,  # item 14
        test_codex_supervisor_review15_sighup_cooperative_stop,         # item 15
        test_codex_supervisor_review16_binding_resets_at_prefers_soonest,  # item 16
        test_codex_supervisor_review17_stop_mid_turn_drains_before_message,  # item 17
        test_codex_supervisor_review18_interrupted_confirms_boundary,   # item 18
    ])
    test_codex_panel_review19_partial_startup_failure_cleans_up()      # item 19

    # task_059 — Docker hygiene: post-rebuild pruning, stale-container
    # reaping, `vibe clean`, and the invariant that none of it can remove
    # a volume.
    test_hygiene_size_parser_decimal_and_binary()
    test_hygiene_reclaimable_excludes_volumes()
    test_hygiene_prune_after_build_is_scoped()
    test_hygiene_prune_silent_when_nothing_reclaimed()
    test_hygiene_helpers_survive_a_broken_docker()
    test_hygiene_stale_container_query_excludes_running()
    test_hygiene_stale_container_removal_never_forces_or_takes_volumes()
    test_hygiene_stale_removal_wired_into_the_recreate_path()
    test_hygiene_prune_wired_after_each_build()
    test_clean_scope_default_and_all()
    test_clean_dry_run_removes_nothing()
    test_clean_without_a_tty_refuses_rather_than_deleting()
    test_clean_yes_removes_containers_and_prunes_scoped()
    test_clean_all_widens_both_sweeps()
    test_clean_never_removes_a_volume_in_any_mode()
    test_clean_rejects_unknown_arguments()
    test_clean_usage_promises_volume_safety()
    test_clean_is_dispatched_before_flag_parsing()
    test_hygiene_check_warns_and_throttles()
    test_hygiene_check_can_be_disabled()
    test_hygiene_check_wired_into_preflight()
    test_image_label_agrees_everywhere()
    test_image_label_is_the_last_dockerfile_instruction()
    test_launcher_has_no_volume_removal_anywhere()
    test_image_carries_vibes_own_version()
    # 2026-09-29 — automatic clean, launch notices, launch log.
    test_clean_empty_label_does_not_shift_fields()
    test_auto_clean_skips_young_containers_and_volumes()
    test_auto_clean_all_is_opt_in_and_keeps_its_guards()
    test_clean_superseded_image_reads_docker_short_ids()
    test_hygiene_cleans_instead_of_only_warning()
    test_hygiene_low_disk_bypasses_daily_throttle_but_not_hourly()
    test_notices_are_replayed_at_hand_over()
    test_launch_log_captures_and_strips()
    test_launch_log_refuses_symlinks()
    test_launch_log_survives_ctrl_c()
    test_launch_log_can_be_disabled()
    test_launch_log_terminal_detection_is_main_shell_only()
    test_colour_env_only_while_the_log_holds_a_terminal()
    test_launch_log_wiring()
    test_stop_guard_blocks_a_live_owned_run()
    test_stop_guard_allow_paths()
    test_stop_guard_caps_refusals_without_a_commit()
    test_stop_guard_wiring()
    test_liveness_ties_each_hook_program_to_its_event()
    test_ask_mode_parks_no_live_run_on_a_question()
    test_every_smoke_test_is_registered_in_the_runner()
    test_vibe_expands_possibly_empty_arrays_safely()
    test_vs_tester_must_show_a_control_can_fail()
    test_vs_model_economy_carries_the_cache_rules()
    test_capabilities_finds_the_mac_account_from_the_ssh_config()
    test_capabilities_missing_mac_key_is_not_available()
    test_capabilities_without_a_mac_account_says_how_to_get_one()
    test_capabilities_parsing_edges()
    test_capabilities_fragment_has_mac_build_discipline()
    test_capabilities_bridge_brief_and_setup_modes()
    test_capabilities_reach_every_agent()
    test_capability_nudge_sends_a_cant_back_once()
    test_capability_nudge_is_wired_into_both_runtimes()
    test_vibe_shot_url_round_trip()
    test_vibe_shot_uploads_a_folder_or_file()
    test_vibe_shot_refusals_and_check()
    test_vibe_shot_playwright_script_parses()
    test_vibe_shot_native_simulator_and_screen()
    test_vibe_shot_native_failure_paths()
    test_vibe_shot_screen_permission_probe_binds_the_function()
    test_auto_update_helpers()
    test_auto_update_rebuilds_when_either_cli_moved()
    test_auto_update_falls_back_when_codex_fails_the_gate()
    test_codex_databases_live_on_a_container_only_volume()
    test_codex_compat_gate_is_wired_and_passes_the_installed_codex()
    test_delegate_refreshes_and_retries_a_connection_failure()
    run_supervisor_tests([
        test_codex_evidence_required_for_every_exit,
        test_codex_completion_identity_and_condition_validation,
        test_codex_transients_reset_but_telemetry_accumulates,
        test_codex_stop_guard_is_separate_and_has_no_fourth_escape,
        test_codex_outer_runner_and_foreign_lock,
        test_codex_detached_handoff_context_conflict_and_stop,
        test_codex_runner_bounds_failures_without_completed_progress,
        test_codex_original_budget_policy_and_retry_deadline,
        test_codex_runner_does_not_mistake_old_completion_for_new_success,
        test_codex_direct_watch_cannot_race_prompt_publication,
        test_codex_new_run_never_discards_unresolved_effects,
        test_codex_outer_runner_recovers_owned_supervisor_crash,
        test_codex_known_completed_turn_recovery_never_replays,
    ])
    test_vibe_shot_is_named_wherever_seeing_comes_up()
    test_statusline_records_the_window_reset()
    test_native_wait_detector()
    test_watchdog_stands_aside_during_a_native_wait()
    test_relaunch_gate_ignores_the_native_wait()
    test_main_body_is_one_brace_group()
    test_container_run_state()
    test_exit_note_names_a_stopped_container()
    test_auto_resume_stops_on_dead_container()
    test_forwarder_logs_unreachable_upstream()
    test_register_names_the_failing_side()
    test_codex_remote_frames_round_trip()
    test_codex_remote_status_clients_revoke()
    test_codex_remote_pair_prints_code_only_to_stdout()
    test_codex_entry_remote_control_runs_owned_server()
    test_codex_entry_remote_control_falls_back_and_refuses()
    test_codex_entry_pairing_offer_on_a_terminal()
    test_codex_remote_wiring()
    test_model_policy_latest_in_class_and_ceiling()
    test_model_policy_review_slot_and_unknown_lead()
    test_model_policy_lead_detection_from_transcripts()
    test_model_policy_older_model_pins()
    test_model_policy_claude_agent_hook()
    test_model_policy_supervisor_pins_run_model()
    test_link_opener_container_side()
    test_link_opener_host_watcher()
    test_link_opener_wiring()
    test_taskandi_v2_ac1_revision_handling()
    test_taskandi_v2_ac1_v1_gate_refusals()
    test_taskandi_v2_ac2_ask_validation()
    test_taskandi_v2_ac3_task_targeting()
    test_taskandi_v2_ac4_comment_time_usage()
    test_taskandi_v2_ac5_flush_v21_fixture()
    test_taskandi_v2_ac5_flush_schema_drift_and_ask_results()
    test_taskandi_v2_ac6_next_task()
    test_taskandi_v2_ac7_poll_v21()
    test_taskandi_v2_ac8_complete_release()
    test_taskandi_v2_ac8b_direct_call_predispatch()
    test_taskandi_v2_ac9_outbox_invariants()
    test_taskandi_v2_ac10_v1_regression_and_diff()
    test_taskandi_v2_ac10_unbound_parity()
    test_taskandi_v2_ac11_usage_importer()
    test_taskandi_v2_ac12_docs_usage_changelog()
    test_taskandi_v2_ac13_no_leakage()
    test_vl_ac1_allow_list_deny()
    test_vl_ac2_allow_refusals()
    test_vl_ac3_registry_fail_closed()
    test_vl_ac3_line_grammar()
    test_vl_ac4_url_refusals()
    test_vl_ac4_accepts()
    test_vl_ac5_darwin_terminal_dry_run()
    test_vl_ac6_darwin_terminals()
    test_vl_ac6_linux()
    test_vl_ac7_terminal_preference()
    test_vl_ac8_dialog_and_assume()
    test_vl_ac8_real_dialog_replies()
    test_vl_unknown_project_dialog()
    test_vl_ac9_rate_limit()
    test_vl_ac10_launch_path_containment()
    test_vl_ac11_help_and_docs()
    test_vl_ac12_no_collateral_change()
    test_vl_ac14_registered_folder()
    test_vl_ac15_wrapper_argv()
    test_vl_ac16_dialog_lock()
    test_vl_ac17_rate_limit_fails_closed()
    test_vl_ac18_link_last_symlinks()
    test_vl_ac19_registry_ownership_and_size()
    test_vl_ac20_assume_only_from_environment()
    test_vl_ac21_uuid_task_ids()
    test_vl_ac22_uuid_task_end_to_end()
    test_vl_ac23_deny_always_withdraws_consent()
    test_vl_ac24_stale_lock_race()
    test_vl_ac25_writers_use_full_usability_check()
    test_vl_ac26_owner_unreadable_registry()
    test_vl_ac27_future_dated_recoverable()
    test_vl_ac28_linear_registry_load()
    test_vl_ac29_unknown_dialog_rate_limit()
    test_launcher_remote_control_default_on()
    test_statusline_records_the_weekly_window()
    test_weekly_limit_vetoes_the_watchdog()
    test_relaunch_countdown_waits_out_a_used_up_week()
    test_live_session_count()
    test_second_session_gets_a_heads_up()
    test_recreate_spares_a_live_session()
    run_supervisor_tests([
        test_codex_supervisor_challenges_a_waiting_exit_once,
        test_codex_supervisor_challenge_rearms_after_a_normal_turn,
        test_codex_supervisor_turn_failures_count_in_a_row,
        test_codex_supervisor_pending_challenge_survives_a_failed_turn,
        test_codex_supervisor_default_ceilings_allow_a_week_of_windows,
    ])
    run_supervisor_tests([
        test_codex_supervisor_context_exceeded_compacts_then_continues,
        test_codex_supervisor_compaction_ceiling_is_fatal,
        test_codex_supervisor_failed_compaction_is_fatal,
        test_codex_supervisor_unfinished_compaction_needs_reconciliation,
        test_codex_supervisor_pending_challenge_survives_a_compaction,
        test_codex_supervisor_legacy_state_adopts_zero_compactions,
        test_codex_supervisor_compactions_count_in_a_row,
        test_codex_supervisor_compaction_refused_by_server,
        test_codex_supervisor_compaction_binds_only_this_threads_turn,
    ])

    test_taskandi_http_ac1_descriptor()
    test_taskandi_http_ac2_wire_per_fixture()
    test_taskandi_http_ac3_host_and_headers()
    test_taskandi_http_ac3_status_refusals_and_source()
    test_taskandi_http_ac4_flush_job_states()
    test_taskandi_http_ac4_direct_and_extras()
    test_taskandi_http_ac5_capabilities_gate()
    test_taskandi_http_ac5b_transport_limits()
    test_taskandi_http_ac6_task_ids()
    test_taskandi_http_ac7_binding_digest()
    test_taskandi_http_ac8_cursors()
    test_taskandi_http_ac9_next_task_shape()
    test_taskandi_http_ac17_unusable_task_id()
    test_taskandi_http_ac10_sessions_and_agents()
    test_taskandi_http_ac11_record_time_and_usage()
    test_taskandi_http_ac12_root_null_targets()
    test_taskandi_http_ac16_limits()
    test_taskandi_http_ac18_list_asks_shape()
    test_taskandi_http_ac13_no_leakage()
    test_taskandi_http_ac14_regression_and_matrix()
    test_taskandi_http_ac15_docs_and_gates()
    test_r6_ac19_launcher_and_supervisor()
    test_r6_ac20_409_detail_fields()
    test_r6_ac21_tls_counts_as_not_sent()
    test_r6_ac22_unusable_id_releases_lease()
    test_r6_ac23_status_invalid_descriptor()
    test_r6_ac24_usage_one_pass()
    test_r6_ac25_origin_in_binding()
    test_r6_ac26_terminal_safe_stdout()
    test_r6_ac27_pending_direct()
    test_r6_ac28_tampered_jobs()
    test_r6_ac29_seam_limits()
    test_r6_ac30_observable_cleanups()
    test_vli_ac1_darwin_dry_run()
    test_vli_ac2_darwin_real_run()
    test_vli_ac3_tool_failures()
    test_vli_ac4_shim_precedence()
    test_vli_ac5_linux()
    test_vli_ac6_launcher_path()
    test_vli_ac7_uninstall()
    test_vli_ac8_status()
    test_vli_ac9_template()
    test_vli_ac10_usage_and_help()
    test_vli_ac11_docs()
    test_vli_ac12_reinstall_safe()
    test_vli_ac13_14_plist_quoting()
    test_vli_ac15_racing_directory()
    test_vli_ac16_macos_default_handler()
    test_vli_ac17_linux_failure_cleanup()
    test_vli_ac18_docs_wording()
    test_vli_ac19_20_shared_helpers()
    test_td_ac1_conditions_per_ask()
    test_td_ac1_task_level_conditions()
    test_td_ac2_answered_and_unjudged()
    test_td_ac3_resolve()
    test_td_ac4_budget()
    test_td_ac5_failure_and_idle()
    test_td_ac6_reclaim_guard()
    test_td_a4_release_flags_and_windows_used()
    test_td_ac7_storage()
    test_td_ac7b_claude_usage()
    test_td_ac7c_pruning()
    test_td_ac8_body_cap()
    test_td_a6_check_argv()
    test_hp_ac9_structure()
    test_hp_ac10_commands()
    test_hp_ac11_docs_and_gates()
    test_rv_ac32_tombstones()
    test_rv_ac33_usage_offset()
    test_rv_ac34_unbound_never_touched()
    test_rv_ac35_renewal_max()
    test_rv_ac36_reclaim_set()
    test_rv_ac37_as_parked()
    test_rv_ac38_open_ask_predicate()
    test_rv_ac39_body_file()
    test_rv_ac40_fixture_pins()
    test_v23_ac1_negotiation()
    test_v23_ac2_binding_digest()
    test_v23_ac3_wire_per_fixture()
    test_v23_ac4_frozen_body_and_resend()
    test_v23_ac5_crash_downgrade_upgrade()
    test_v23_ac6_complete_release()
    test_v23_family_treated_alike()
    test_v23_ac7_error_table()
    test_v23_ac8_seq_cursor()
    test_v23_ac9_offer_schema()
    test_v23_ac10_next_task_named()
    test_v23_ac11_at()
    test_v23_ac12_decide()
    test_v23_ac13_server_limits()
    test_v23_ac14_harness()
    test_v23_ac16_fixtures_docs_limits()
    test_v23_ac17_v22_negotiation()
    test_v23_ac18_new_connection()
    test_v23_ac19_definite_answers()
    test_v23_ac20_not_sent()
    test_v23_ac21_limits_after_send()
    test_v23_ac22_at_not_identity()
    test_v23_ac23_spent_contract()
    test_v23_ac24_whole_workspace()
    test_v23_ac25_action_bound()
    test_v23_ac26_frozen_integrity()
    test_v23_ac28_prose()
    test_v23_ac29_non_proof_answers()
    test_prop_ac1_wire()
    test_prop_ac2_payload()
    test_prop_ac3_repeat()
    test_prop_ac4_gating()
    test_prop_ac5_resend_reconcile()
    test_prop_ac6_results()
    test_prop_ac7_ledger()
    test_prop_ac8_duplicates_caps()
    test_prop_ac9_self_dispatch()
    test_prop_ac10_update_targets()
    test_prop_ac12_harness()
    test_prop_ac14_docs_fixtures()
    test_c2_ac15_updates_ledger()
    test_c2_ac16_claimed_limits()
    test_c2_ac17_order()
    test_c2_ac18_ids()
    test_c2_ac19_stampless()
    test_c2_ac20_retry()
    test_c2_ac21_reconciled()
    test_c2_ac22_session_agent()
    test_c2_ac23_limits_when_needed()
    test_c2_ac24_hostile()
    test_c2_ac25_secrets()
    test_c2_ac26_terminal_safe()
    test_c2_ac27_prose()
    test_readme_taskandi_section()
    test_cx_ac1_foreign_owner()
    test_cx_ac2_unreadable_dir_cap()
    test_cx_helper_reason_codes()
    test_cx_ac3_writers_refuse()
    test_cx_ac4_umask_dir()
    test_cx_ac5_existing_messages_literal()
    test_cx_ac7_shared_helper_static()
    test_cx_ac9_allow_refuses_writable_dir_without_file()
    test_cx_ac10_not_regular()
    test_cx_ac11_unknown_code_fails_closed()
    test_cx_ac11_source_level()
    test_guard_model_credential_helper()
    test_guard_model_files()
    test_guard_model_push()
    test_guard_model_firewall_allows_only_the_list()
    test_guard_model_firewall_second_run_changes_nothing()
    test_guard_model_firewall_every_failure_stays_closed()
    test_guard_model_firewall_two_runs_at_once()
    test_guard_model_start_command_needs_the_firewall()

    print()
    if FAILURES:
        print(f"✗ {len(FAILURES)} check(s) failed:")
        for name, detail in FAILURES:
            print(f"    - {name}")
            if detail:
                snippet = detail.strip().replace("\n", " | ")[:160]
                print(f"      {snippet}")
        return 1

    print("✓ smoke tests passed")
    return 0
