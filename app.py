import hashlib
import hmac
import os
import random
import re
import secrets
from datetime import date, datetime, timedelta, timezone
import urllib.error
from urllib.parse import parse_qs, urlparse
from pathlib import Path

_ROOT = Path(__file__).resolve().parent


def _load_env_file(path: Path) -> None:
    """Load KEY=VALUE lines from a .env file (does not override existing env vars)."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if not key:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(key, value)


_load_env_file(_ROOT / ".env")

from flask import Flask, render_template, request, session, redirect, url_for, jsonify, flash, g, send_from_directory, Response, abort, has_request_context
from flask_login import LoginManager, current_user, login_required, login_user, logout_user, user_logged_in, user_logged_out
from jinja2.exceptions import TemplateNotFound
from markupsafe import Markup
import sqlite3
import json
import uuid
import mimetypes

mimetypes.add_type('application/wasm', '.wasm')
from topics_data import TOPIC_CONTENT
from topic_registry import TOPICS, iter_topics, topic_mode_capabilities
from generators.eursc.science_shared import (
    IBL_PAGES,
    accuracy_targets,
    antagonistic_pair,
    atom_molecule_boxes,
    body_lever,
    canal_boxes,
    carbon_cycle_steps,
    charge_pair,
    circuit_boxes,
    circulation_boxes,
    distance_time_graph,
    ear_boxes,
    earth_sun_moon,
    eye_boxes,
    factor_boxes,
    force_pair,
    force_vectors,
    habit_bars,
    infection_chain,
    key_boxes,
    lab_bench,
    lever_boxes,
    lifecycle_boxes,
    magnet_poles,
    menstrual_cycle_steps,
    organ_labels,
    outbreak_bars,
    particle_states,
    ph_scale,
    ramp_tradeoff,
    reflection_rays,
    ruler_scale,
    sankey_bars,
    simple_machines,
    signal_detect,
    solar_scale,
    trophic_boxes,
    water_cycle_steps,
    work_fd,
    SYLLABUS_MODULES,
)
from generators.shared.lesson_quiz import (
    LESSON_QUIZ_MIX,
    build_lesson_mcq_quiz,
    build_lesson_quiz,
    grade_lesson_quiz_problem,
    lesson_quiz_problems_are_mixed,
    topic_supports_lesson_mcq,
    topic_supports_lesson_quiz,
)
from generators.alevel.magnetism import (
    aqa_mag_faradays_law,
    aqa_mag_flux_linkage,
    aqa_mag_motor_effect,
    aqa_mag_particle_path,
    aqa_mag_transformers,
)
from generators.alevel.photoelectric import (
    aqa_pe_basic,
    aqa_pe_debroglie,
    aqa_pe_photoelectric_equation,
    aqa_pe_stopping_potential,
    aqa_pe_threshold_frequency,
)
from generators.gcse.physics import (
    rad_diff_compare_alpha_beta_gamma,
    rad_found_atom_structure,
    rad_inter_alpha_equation,
)
from generators.shared import option_notes
from generators.shared.answer_record import public_problems
from generators.shared.misconceptions import LADDER_COPY, graded_message
from generators.shared.utils import format_light_markdown
from generators.shared.lesson_assist import (
    daily_limit_ip,
    daily_limit_session,
    generate_explanation,
    is_enabled as lesson_assist_enabled,
    user_facing_error,
    validate_payload,
)
from generators.shared.variant_utils import (
    ADVANCED_MODES,
    normalize_mode,
    resolve_variant_callable,
    variant_is_randomizable,
)
from generators.shared.whole_pool import generate_from_pool, uses_whole_pool
from generators.eursc import maths as eursc_maths
from generators.eursc import maths_course as eursc_maths_course
from generators.eursc import maths_syllabus as eursc_maths_syllabus
from generators.eursc import maths67 as eursc_maths67
from generators.shared.conventions import eursc_value
from models.user import (
    User,
    can_access_difficulty,
    normalize_email,
    normalize_handle,
    validate_email,
    validate_handle,
    validate_password,
)
from models.social import (
    get_maths_course,
    get_maths67_course,
    set_maths_course,
    set_maths67_course,
    VISIBILITY_CHOICES,
    VISIBILITY_FOLLOWERS,
    VISIBILITY_PRIVATE,
    ACTIVITY_SET_WORK_ANSWERED,
    ACTIVITY_RETRY_CORRECT,
    ACTIVITY_HINT_CORRECT,
    VISIBILITY_PUBLIC,
    ACTIVITY_LESSON_STEP_COMPLETED,
    ACTIVITY_MCQ_ANSWERED,
    ACTIVITY_QUESTION_GENERATED,
    ACTIVITY_QUESTION_SHARED,
    ACTIVITY_QUIZ_COMPLETED,
    ACTIVITY_SUGGESTION_SENT,
    ACTIVITY_TOPIC_OPENED,
    can_view_profile,
    ensure_user_profile,
    follow_user,
    follower_count,
    following_count,
    get_activity_summary,
    get_profile_settings,
    get_user_by_handle,
    is_following,
    lesson_progress_summary,
    list_activity_events,
    list_followers,
    list_following,
    list_followed_feed,
    list_recent_practised_topics,
    normalize_feed_filter,
    FEED_FILTER_ALL,
    FEED_FILTER_LESSONS,
    FEED_FILTER_QUIZZES,
    FEED_FILTER_SHARES,
    THEME_CHOICES,
    THEME_SYSTEM,
    normalize_theme_preference,
    MOTION_CHOICES,
    MOTION_SYSTEM,
    normalize_motion_preference,
    ZORP_SOUND_CHOICES,
    CELEBRATION_FULL,
    CELEBRATION_MODES,
    normalize_celebration_mode,
    ZORP_SOUND_OFF,
    normalize_zorp_sound,
    public_guide_state,
    quiz_stats_summary,
    record_activity_event as _record_activity_event_raw,
    record_mcq_answered,
    record_question_generated,
    record_quiz_completed,
    record_topic_opened,
    search_users_by_handle,
    search_following_by_handle,
    apply_new_account_defaults,
    set_guide_origin,
    start_app_tour,
    guide_tour_finished,
    mark_tour_finished,
    set_welcome_state,
    unfollow_user,
    update_profile_settings,
    validate_guide_patch,
)
from models.sharing import (
    SUGGESTION_DISMISSED,
    SUGGESTION_OPENED,
    SUGGESTION_PENDING,
    can_view_share,
    count_pending_suggestions,
    create_shared_question,
    create_suggestion,
    dismiss_suggestion,
    get_shared_question,
    get_suggestion,
    list_suggestions_inbox,
    mark_suggestion_opened,
)
from models.notifications import (
    NOTIFICATION_CHALLENGE,
    NOTIFICATION_CHALLENGE_COMPLETE,
    NOTIFICATION_CLASS_INVITE,
    NOTIFICATION_FOLLOW,
    NOTIFICATION_MILESTONE,
    NOTIFICATION_STUDY_PAIR,
    NOTIFICATION_SUGGESTION,
    count_unread_notifications,
    create_notification,
    list_notifications,
    mark_all_notifications_read,
    mark_class_invite_notifications_read,
    mark_notification_read,
    mark_study_pair_notifications_read,
    mark_suggestion_notifications_read,
)
from models.user_data import (
    clear_lesson_progress,
    delete_saved_problem,
    enrich_quiz_attempt_problems,
    get_lesson_progress,
    get_quiz_attempt,
    get_generator_mcq_attempt,
    get_saved_problem,
    get_practice_streak,
    list_generator_mcq_attempts,
    list_generator_mcq_attempts_for_display,
    list_lesson_progress,
    list_quiz_attempts,
    list_saved_problems,
    record_generator_mcq_attempt,
    record_quiz_attempt,
    save_problem,
    update_saved_problem,
    upsert_lesson_progress,
    award_new_lesson_steps,
    valid_lesson_step_keys,
)
from models.gamification import (
    MILESTONE_CATALOG,
    MILESTONE_TOUR,
    MILESTONE_PERFECT_1,
    PHASE2_BACKFILL_KEYS,
    award_tour_badge,
    backfill_quiet_badges,
    quiet_badges_to_announce,
    mark_quiet_badges_announced,
    badge_display,
    effort_weight,
    evaluate_milestones,
    friend_accuracy_leaderboard,
    friend_effort_leaderboard,
    get_study_streak,
    get_weekly_recap,
    latest_pose_milestone,
    level_up_between,
    lifetime_effort_xp,
    list_user_milestones,
    milestone_meta,
    personal_best_quiz,
    record_study_day,
    streak_ring_progress,
    streak_week_dots,
    streak_calendar,
    study_streak_at_risk,
    topic_mastery_map,
    weekly_effort_by_day,
    weekly_effort_xp,
    recent_accuracy_trend,
    xp_level_progress,
)
from models.topic_status import topic_status_map
from models.buddy import BUDDY_FACES, build_buddy_prompt
from models.problem_queue import (
    clear_problem_queue as clear_db_problem_queue,
    get_problem_queue as get_db_problem_queue,
    save_problem_queue as save_db_problem_queue,
)
from models.moderation import (
    REPORT_TYPES,
    block_user,
    create_report,
    is_blocked,
    list_blocked_users,
    unblock_user,
)
from models.rate_limit import check_and_increment_rate_limit
from models.api_tokens import (
    create_api_token,
    get_token_row_by_raw,
    list_user_tokens,
    revoke_all_tokens,
    revoke_token_by_raw,
    touch_token_use,
)
from models.account_deletion import delete_user_account
from models.data_export import build_user_export
from models.login_lockout import (
    clear_login_failures,
    is_login_locked,
    record_login_failure,
)
from models.auth_tokens import (
    consume_email_verification_token,
    consume_password_reset_token,
    create_email_verification_token,
    create_password_reset_token,
    peek_password_reset_token,
)
from models.privacy import (
    controller_name,
    hashed_ip,
    ico_registration_number,
    privacy_contact_email,
)
from models.quicktest import (
    build_quicktest_problems,
    can_access_quicktest,
    load_quicktest_session,
    make_session_id,
    save_quicktest_session,
)
from models.lesson_quiz import (
    can_access_lesson_quiz,
    load_lesson_quiz_session,
    make_lesson_quiz_session_id,
    save_lesson_quiz_session,
)
from models.email_digest import (
    build_weekly_digest_payload,
    disable_weekly_digest,
    mail_config,
    render_digest_html,
    render_digest_subject,
    render_digest_text,
    send_test_weekly_digest,
    send_email_message,
    verify_unsubscribe_token,
)
from models.challenges import (
    CHALLENGE_COMPLETE,
    CHALLENGE_DECLINED,
    CHALLENGE_PENDING,
    count_actionable_challenges,
    build_head_to_head,
    create_challenge,
    decline_challenge,
    get_challenge,
    list_challenges_for_user,
    make_challenge_seed,
    serialize_challenge,
    submit_challenge_attempt,
    user_has_submitted,
    user_role_in_challenge,
)
from models.study_pairs import (
    PAIR_PENDING,
    accept_study_pair,
    buddy_weekly_recap,
    decline_study_pair,
    end_study_pair,
    get_active_study_pair,
    get_study_pair_row,
    invite_study_pair,
    list_pending_study_pair_invites,
    serialize_study_pair,
)
from models.qotd import (
    LEGACY_TRACK,
    current_day_key,
    daily_question,
    daily_track_for,
    daily_tracks,
    friend_qotd_leaderboard,
    friend_qotd_week_leaderboard,
    get_user_attempt,
    qotd_window_day_keys,
    record_qotd_answer,
    set_daily_track,
    track_choices,
    viewer_daily,
    viewer_week_dots,
)
from models.bot import (
    ensure_system_bot,
    is_bot_user,
    qotd_challenge_card,
)
from models import svg_kit
from models import zorp_kit
from models import zorp_wardrobe
from models import story as zorp_story
from models import badge_shelf
from models import progress_bits
from models import zorp_rig
from models.avatar import (
    AVATAR_BACKGROUNDS,
    AVATAR_EXTRAS,
    AVATAR_FACES,
    DEFAULT_AVATAR,
    apply_avatar_extra_policy,
    attach_avatars,
    avatar_extra_options,
    parse_avatar,
)
from models.lesson_search import ensure_lesson_search_index, search_lesson_keywords
from models.weak_topics import analyze_weak_topics, serialize_weak_topic
from models.cohort_stats import (
    MIN_SAMPLE_SIZE as COHORT_MIN_SAMPLE_SIZE,
    compute_problem_key,
    record_and_get_cohort,
)
from models.reflections import (
    DEFAULT_LIMIT as REFLECTIONS_DEFAULT_LIMIT,
    MAX_LIMIT as REFLECTIONS_MAX_LIMIT,
    MAX_REFLECTION_TEXT,
    PROMPT_TYPE_LABELS,
    PROMPT_TYPES as REFLECTION_PROMPT_TYPES,
    get_reflection,
    list_reflections,
    save_reflection,
)
from models.skill_gaps import (
    DEFAULT_LIMIT as SKILL_GAPS_DEFAULT_LIMIT,
    DEFAULT_LOOKBACK_DAYS as SKILL_GAPS_LOOKBACK_DAYS,
    analyze_skill_gaps,
    prompt_type_label,
)
from models.revision_planner import (
    MAX_EXAM_LEAD_DAYS,
    build_revision_plan,
    delete_revision_plan_settings,
    get_revision_plan_settings,
    revision_plan_for_user,
    upsert_revision_plan_settings,
)
from models.class_progress import (
    class_aggregates,
    enrich_roster,
    student_progress,
)
from models.class_assignments import (
    STATUS_COMPLETE,
    MAX_ASSIGNMENT_QUESTIONS,
    MIN_ASSIGNMENT_QUESTIONS,
    NOT_FROZEN_KEYS,
    SERVER_ONLY_KEYS,
    consume_preview,
    create_assignment,
    get_assignment_for_teacher,
    get_class_work_for_student,
    list_assignments_for_teacher,
    list_class_work_for_student,
    resolve_recipients,
    save_preview,
    serialize_assignment_summary,
    serialize_preview,
    serialize_student_work,
    serialize_student_work_list_item,
    serialize_teacher_assignment,
    submit_student_answer,
)
from models.class_audit import list_class_audit, serialize_audit_event
from models.class_csv import assignments_csv, roster_csv
from models.class_invites import (
    accept_invite,
    cancel_invite,
    decline_invite,
    invite_student,
    list_pending_invites_for_class,
    list_pending_invites_for_student,
    serialize_invite,
)
from models.classes import (
    CLASS_ACTIVE_MEMBER_CAP,
    CLASS_NAME_MAX,
    JOIN_DISCLOSURE,
    archive_class,
    create_class,
    disclosure_payload,
    enable_teacher,
    get_class_for_teacher,
    join_class,
    list_classes_for_student,
    list_classes_for_teacher,
    list_roster,
    remove_student,
    rotate_join_code,
    serialize_class,
    serialize_roster_member,
    serialize_student_class,
    serialize_teacher_status,
    teacher_is_enabled,
    teacher_owns_class,
)
from models.revision_queue import (
    DUE_TODAY_LIMIT,
    complete_revision_item,
    dismiss_revision_item,
    list_revision_queue,
    serialize_revision_item,
    sync_revision_queue,
)

_DEFAULT_SECRET_KEY = 'dev-secret-key-for-local-testing'


def _is_production_signal():
    site = (os.environ.get('SITE_URL') or '').strip().lower()
    return site.startswith('https://') or os.environ.get('FLASK_ENV') == 'production'


def _refuse_testing_in_production():
    if os.environ.get('PB_TESTING') == '1' and _is_production_signal():
        raise RuntimeError(
            'PB_TESTING=1 cannot be combined with a production SITE_URL or FLASK_ENV=production. '
            'That flag disables CSRF and rate limits.'
        )


_refuse_testing_in_production()


def _configure_secret_key():
    configured = os.environ.get('SECRET_KEY')
    testing = (
        os.environ.get('PB_TESTING') == '1'
        or os.environ.get('FLASK_ENV') == 'testing'
        or bool(os.environ.get('PYTEST_CURRENT_TEST'))
    )
    allow_dev = os.environ.get('PB_ALLOW_DEV_SECRET') == '1'
    if configured and configured != _DEFAULT_SECRET_KEY:
        return configured
    if testing or allow_dev:
        return configured or _DEFAULT_SECRET_KEY
    raise RuntimeError(
        'SECRET_KEY must be set to a non-default value. '
        'Copy .env.example to .env and set SECRET_KEY, or set PB_ALLOW_DEV_SECRET=1 for local-only use.'
    )


app = Flask(__name__)
app.secret_key = _configure_secret_key()
# Local dev: reload Jinja templates when files change (debug off still caches by default).
_dev_local = (
    os.environ.get('FLASK_DEBUG', '0').strip() in ('1', 'true', 'True')
    or os.environ.get('PB_ALLOW_DEV_SECRET', '').strip() in ('1', 'true', 'True')
    or os.environ.get('PB_TESTING') == '1'
)
app.config['TEMPLATES_AUTO_RELOAD'] = _dev_local
app.config['REMEMBER_COOKIE_DURATION'] = timedelta(days=30)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# Secure cookies when explicitly enabled or when SITE_URL is https (production).
_secure_cookies = (
    os.environ.get('SESSION_COOKIE_SECURE', '').strip() in ('1', 'true', 'True')
    or (os.environ.get('SITE_URL') or '').lower().startswith('https://')
)
app.config['SESSION_COOKIE_SECURE'] = _secure_cookies
app.config['REMEMBER_COOKIE_HTTPONLY'] = True
app.config['REMEMBER_COOKIE_SAMESITE'] = 'Lax'
app.config['REMEMBER_COOKIE_SECURE'] = _secure_cookies
app.jinja_env.globals['svg_kit'] = svg_kit
app.jinja_env.globals['zorp_kit'] = zorp_kit
app.jinja_env.globals['zorp_wardrobe'] = zorp_wardrobe
app.jinja_env.globals['zorp_rig'] = zorp_rig
app.jinja_env.globals['option_note_qid'] = lambda problem: (
    option_notes.fingerprint(problem) if isinstance(problem, dict) and problem.get('option_notes') else ''
)
app.jinja_env.globals['ladder_copy'] = LADDER_COPY   # the words around the hint ladder (docs/GCSE_MATHS_HINTS.md section 17)

login_manager = LoginManager()


@app.before_request
def _assign_csp_nonce():
    g.csp_nonce = secrets.token_urlsafe(16)


@app.before_request
def _enforce_api_csrf():
    if request.method not in ('POST', 'PUT', 'PATCH', 'DELETE'):
        return None
    if not request.path.startswith('/api/'):
        return None
    # Legacy lesson-progress validates CSRF itself; still OK to double-check.
    if _api_csrf_ok():
        return None
    if _wants_json_response() or request.path.startswith('/api/'):
        return _api_error('Invalid or missing CSRF token', 403, 'invalid_csrf')
    flash_for('index', 'Your session expired. Please try again.', 'error')
    return redirect(url_for('index'))


def _csrf_token():
    token = session.get('_csrf_token')
    if not token:
        token = secrets.token_hex(32)
        session['_csrf_token'] = token
        session.modified = True
    return token


def _validate_csrf(form_token):
    # Smoke/CI: skip CSRF so scripted form posts stay simple (API still uses Bearer).
    if os.environ.get('PB_TESTING') == '1' or app.config.get('TESTING'):
        return True
    expected = session.get('_csrf_token', '')
    if not form_token or not expected:
        return False
    return secrets.compare_digest(str(form_token), str(expected))


_PAGE_FLASH_SESSION_KEY = '_page_flashes'


def flash_for(page, message, category='message'):
    """Queue a flash message visible only on templates that call pop_flashes_for(page)."""
    bucket = session.setdefault(_PAGE_FLASH_SESSION_KEY, {})
    bucket.setdefault(page, []).append({'category': category, 'message': message})
    session.modified = True


def pop_flashes_for(page):
    """Return and clear flash messages scoped to a page endpoint name."""
    bucket = session.get(_PAGE_FLASH_SESSION_KEY, {})
    messages = bucket.pop(page, [])
    if bucket:
        session[_PAGE_FLASH_SESSION_KEY] = bucket
    else:
        session.pop(_PAGE_FLASH_SESSION_KEY, None)
    session.modified = True
    return [(item['category'], item['message']) for item in messages]


def _public_site_url():
    cfg = mail_config()
    base = (cfg.get('site_url') or '').rstrip('/')
    if base:
        return base
    try:
        return (request.url_root or '').rstrip('/')
    except RuntimeError:
        return ''


def _send_verify_email(user, raw_token):
    link = f'{_public_site_url()}/verify-email/{raw_token}'
    subject = 'Confirm your Problem Bank email'
    text = (
        f'Hi @{user.handle},\n\nConfirm your email by opening this link:\n{link}\n\n'
        'If you did not create this account, you can ignore this message.\n'
    )
    html = (
        f'<p>Hi @{user.handle},</p><p>Confirm your email: '
        f'<a href="{link}">{link}</a></p>'
        '<p>If you did not create this account, ignore this message.</p>'
    )
    send_email_message(user.email, subject, html, text)


def _send_reset_email(user, raw_token):
    link = f'{_public_site_url()}/reset-password/{raw_token}'
    subject = 'Reset your Problem Bank password'
    text = (
        f'Hi @{user.handle},\n\nReset your password using this link (valid for 60 minutes):\n{link}\n\n'
        'If you did not ask for this, you can ignore this message.\n'
    )
    html = (
        f'<p>Hi @{user.handle},</p><p>Reset your password (valid for 60 minutes): '
        f'<a href="{link}">{link}</a></p>'
        '<p>If you did not ask for this, ignore this message.</p>'
    )
    send_email_message(user.email, subject, html, text)


def _require_verified_email():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    if current_user.email_verified:
        return None
    flash_for('profile_settings', 'Confirm your email before exporting or deleting your account.', 'error')
    return redirect(url_for('profile_settings'))


app.template_global()(pop_flashes_for)


def _safe_redirect_target(candidate, default_endpoint='profile'):
    """Allow only same-origin relative paths (reject protocol-relative //evil)."""
    if not candidate or not isinstance(candidate, str):
        return url_for(default_endpoint)
    target = candidate.strip()
    # Control characters and inner whitespace first: browsers and Werkzeug drop a tab or a newline, so "/\t/evil"
    # would become "//evil" (Phase 6 review).
    if any(ord(ch) < 0x20 or ord(ch) == 0x7f or ch.isspace() for ch in target):
        return url_for(default_endpoint)
    if not target.startswith('/') or target.startswith('//') or '\\' in target:
        return url_for(default_endpoint)
    if ':' in target.split('?', 1)[0]:
        return url_for(default_endpoint)
    parts = urlparse(target)
    if parts.scheme or parts.netloc:
        return url_for(default_endpoint)
    return target


def _bearer_authenticated():
    return getattr(g, 'api_token_id', None) is not None


def _extract_csrf_token():
    token = request.headers.get('X-CSRF-Token') or request.headers.get('X-CSRFToken')
    if token:
        return token
    if request.form:
        token = request.form.get('csrf_token')
        if token:
            return token
    payload = request.get_json(silent=True)
    if isinstance(payload, dict):
        return payload.get('csrf_token')
    return None


def _api_csrf_ok():
    """Cookie-session API writes need CSRF; Bearer and PB_TESTING are exempt."""
    if _rate_limits_disabled():
        return True
    if _bearer_authenticated():
        return True
    return _validate_csrf(_extract_csrf_token())


def _wants_json_response():
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return True
    best = request.accept_mimetypes.best_match(['application/json', 'text/html'])
    return best == 'application/json'


def _render_problem_field(text):
    if not text:
        return ''
    text = str(text)
    if any(marker in text.lower() for marker in _BLOCK_HTML_MARKERS):
        return text
    return str(format_question_html(text))


def _problem_client_payload(problem):
    payload = {
        'question_html': _render_problem_field(problem.get('question')),
        'solution_html': _render_problem_field(problem.get('solution')),
        'hint_html': _render_problem_field(problem.get('hint')),
        'marks': problem.get('marks'),
        'options': problem.get('options') or [],
        'correct_answer': problem.get('correct_answer'),
        'variant_name': problem.get('variant_name'),
    }
    if problem.get('correct_answer_raw') is not None:
        payload['correct_answer_raw'] = str(problem['correct_answer_raw'])
        payload['answer_type'] = problem.get('answer_type') or 'number'
        hint = problem.get('answer_format_hint')
        if hint:
            payload['answer_format_hint'] = hint
        labels = problem.get('answer_labels')
        if labels:
            payload['answer_labels'] = labels
        sep = problem.get('answer_pair_sep')
        if sep:
            payload['answer_pair_sep'] = sep
        field_types = problem.get('answer_field_types')
        if field_types:
            payload['answer_field_types'] = field_types
        field_options = problem.get('answer_field_options')
        if field_options:
            payload['answer_field_options'] = field_options
        field_pick_counts = problem.get('answer_field_pick_counts')
        if field_pick_counts:
            payload['answer_field_pick_counts'] = field_pick_counts
        row_sizes = problem.get('answer_field_row_sizes')
        if row_sizes:
            payload['answer_field_row_sizes'] = row_sizes
        group_labels = problem.get('answer_field_group_labels')
        if group_labels:
            payload['answer_field_group_labels'] = group_labels
        if problem.get('answer_inline_sections'):
            payload['answer_inline_sections'] = True
        section_keys = problem.get('answer_field_section_keys')
        if section_keys:
            payload['answer_field_section_keys'] = section_keys
        template_kind = problem.get('answer_template_kind')
        if template_kind:
            payload['answer_template_kind'] = template_kind
        subject = problem.get('answer_subject')
        if subject:
            payload['answer_subject'] = subject
        wrong_hint = problem.get('answer_wrong_hint')
        if wrong_hint:
            payload['answer_wrong_hint'] = wrong_hint
        text_keywords = problem.get('answer_text_keywords')
        if text_keywords:
            payload['answer_text_keywords'] = text_keywords
        text_required = problem.get('answer_text_required')
        if text_required is not None:
            payload['answer_text_required'] = text_required
        input_lines = problem.get('answer_input_lines')
        if input_lines is not None:
            payload['answer_input_lines'] = input_lines
        field_hints = problem.get('answer_field_hints')
        if field_hints:
            payload['answer_field_hints'] = field_hints
        answer_tests = problem.get('answer_tests')
        if answer_tests:
            payload['answer_tests'] = answer_tests
        python_starter = problem.get('answer_python_starter')
        if python_starter:
            payload['answer_python_starter'] = python_starter
    return payload

_BLOCK_HTML_MARKERS = ('<svg', '<div', '<table', '<pre', '<figure')


def _field_option_labels(options):
    labels = {}
    for item in options or []:
        if isinstance(item, dict):
            sid = str(item.get('id') or '').strip()
            text = str(item.get('text') or '').strip()
            if sid:
                labels[sid] = text or sid
    return labels


def format_readable_multipart_answer(value, problem=None):
    """Turn stored number_fields answers into a student-readable line."""
    text = str(value or '')
    if not text:
        return ''
    problem = problem or {}
    types = list(problem.get('answer_field_types') or [])
    options = list(problem.get('answer_field_options') or [])
    if not types:
        return text.replace('\x1e', ' · ')

    if '\x1e' in text:
        parts = text.split('\x1e')
    elif any(ft in ('pick', 'order') for ft in types):
        parts = [text]
    else:
        parts = text.split('|')

    rendered = []
    for i, part in enumerate(parts):
        ft = types[i] if i < len(types) else 'number'
        part = str(part or '').strip()
        field_opts = options[i] if i < len(options) else None
        if ft in ('pick', 'order'):
            mapping = _field_option_labels(field_opts)
            labels = [mapping.get(item, item) for item in part.split('|') if item]
            rendered.append(', '.join(labels) if labels else part)
        elif ft == 'mcq':
            letter = part[:1].upper()
            if isinstance(field_opts, (list, tuple)) and letter:
                idx = ord(letter) - ord('A')
                if 0 <= idx < len(field_opts) and not isinstance(field_opts[idx], dict):
                    rendered.append(f'{letter}. {field_opts[idx]}')
                    continue
            rendered.append(letter or part)
        else:
            rendered.append(part)
    return ' · '.join(item for item in rendered if item)


@app.template_filter('readable_multipart_answer')
def readable_multipart_answer(value, problem=None):
    """Show structured number_fields answers without the RS separator."""
    return format_readable_multipart_answer(value, problem)


@app.template_filter('split_question_sections')
def split_question_sections(value, section_keys):
    """Split a multipart question into intro + labelled sections for inline fields."""
    q = str(value or '')
    keys = [str(k) for k in (section_keys or []) if k]
    if not keys:
        return {'intro': q, 'sections': []}

    def _section_pos(text, key, start=0):
        """Find section start; supports (a), (i), (ii), and <strong>(ii)</strong> markers."""
        key = str(key).strip()
        if not key:
            return -1
        if key.startswith('(') and key.endswith(')'):
            inner = key[1:-1]
            markers = [
                f'<strong>{key}</strong>',
                f'<strong>{inner})</strong>',
                key,
            ]
            if len(inner) == 1:
                markers.append(f'{inner})')
            for marker in markers:
                pos = text.find(marker, start)
                if pos >= 0:
                    return pos
            return -1
        return text.find(key, start)

    key_positions = []
    search_from = 0
    for key in keys:
        pos = _section_pos(q, key, search_from)
        if pos < 0:
            continue
        key_positions.append((key, pos))
        search_from = pos + 1

    if not key_positions:
        return {'intro': q, 'sections': []}

    intro = q[:key_positions[0][1]].strip()
    sections = []
    for i, (key, pos) in enumerate(key_positions):
        end = key_positions[i + 1][1] if i + 1 < len(key_positions) else len(q)
        sections.append({'key': key, 'text': q[pos:end].strip()})
    return {'intro': intro, 'sections': sections}


@app.template_filter('format_question_html')
def format_question_html(value):
    """Format question/solution HTML: newlines, **bold**, leave diagrams intact."""
    if not value:
        return ''
    text = str(value)
    if any(marker in text.lower() for marker in _BLOCK_HTML_MARKERS):
        return Markup(text)
    text = text.replace('\n', '<br>\n')
    return Markup(format_light_markdown(text))


_NAV_TAB_ENDPOINTS = {
    'practice': {'index', 'quicktest_question', 'quicktest_results'},
    'learn': {'topics_index', 'topic_page', 'lesson_mcq_quiz', 'lesson_mcq_results', 'view_quiz_attempt'},
    'daily': {'qotd_page'},
    'compete': {'friend_leaderboard_page', 'challenges_list', 'challenge_new', 'challenge_detail'},
    'profile': {
        'profile', 'profile_settings', 'public_profile', 'public_profile_followers',
        'public_profile_following', 'site_search', 'suggestions_inbox', 'view_suggestion',
    },
    'about': {'about'},
    'login': {'login', 'register'},
}


def _resolve_nav_tab(endpoint):
    if not endpoint:
        return None
    for tab, names in _NAV_TAB_ENDPOINTS.items():
        if endpoint in names:
            return tab
    return None


_GUIDE_MILESTONES = {
    key: {
        'emoji': (meta or {}).get('emoji') or '★',
        'title': (meta or {}).get('title') or key,
    }
    for key, meta in MILESTONE_CATALOG.items()
}

_QUIZ_RUNNER_ENDPOINTS = frozenset({
    'lesson_mcq_quiz',
    'lesson_mcq_question',
    'lesson_mcq_results',
    'quicktest_question',
    'quicktest_results',
    'view_quiz_attempt',
    'challenge_detail',
})
# E10 phase 4: the quiz runner stays quiet while questions are on screen, but a results page may play the badge stage
# (static/js/guide.js reads body[data-guide-quiz-results]; the pending badge list is emitted on these and every other page).
_QUIZ_RESULTS_ENDPOINTS = frozenset({
    'lesson_mcq_results',
    'quicktest_results',
    'view_quiz_attempt',
})
_PENDING_MILESTONES_MAX = 8


def _quiz_results_now():
    """E10 review fix 6: is this request a quiz results page (where the quiz-runner quiet rule lifts)? Decided per request, not
    from the endpoint name alone: a challenge page is a results page once the viewer has submitted (challenge_detail sets
    g.pb_results_page); the three results endpoints always are."""
    return request.endpoint in _QUIZ_RESULTS_ENDPOINTS or bool(getattr(g, 'pb_results_page', False))


def _pending_may_emit():
    """E10 review fix 7: only a page the pupil is actually looking at may read (and so clear) the pending lists. Not the
    offline page (the service worker precaches it with the pupil's cookie), not any error page (a 404, a static 404, a 500), and
    not a background fetch: a request carrying `Service-Worker`, a `Sec-Fetch-Dest` other than `document`, or a `Sec-Fetch-Mode`
    other than `navigate`. Clients that send none of these headers (older browsers, the Flask test client) count as navigations.
    2026-11-10 (E11 Phase 0, docs/BADGES_AND_CELEBRATIONS_PLAN.md 1.1): a page load that our service worker relays (sw.js
    `fetch(request)`, so every page after a pupil's first visit) arrives with `Sec-Fetch-Mode: navigate` but `Sec-Fetch-Dest: empty`.
    Refusing that hid every page-delivered badge and moment. A `navigate` request is a page load, so it now counts whatever its
    Dest says, except a frame (a page shown inside another page is not what the pupil is looking at). Without a mode, a
    `Sec-Fetch-Dest` other than `document` is still a background request."""
    if request.endpoint in (None, 'offline', 'static') or getattr(g, 'pb_error_page', False):
        return False
    headers = request.headers
    if headers.get('Service-Worker'):
        return False
    mode = headers.get('Sec-Fetch-Mode')
    dest = headers.get('Sec-Fetch-Dest')
    if mode:
        return mode == 'navigate' and dest not in _FRAME_DESTS
    if dest and dest != 'document':
        return False
    return True


_FRAME_DESTS = frozenset({'iframe', 'frame', 'embed', 'object', 'fencedframe'})


def _storage_ns():
    """E11 Phase 0 (docs/BADGES_AND_CELEBRATIONS_PLAN.md 1.2): the name the page scripts add to the browser storage keys that
    hold one pupil's state (lesson ticks, the guide's local copy, celebrated flags, the corner Zorp's flags), so pupils who share
    a browser never see or block each other's. Opaque and stable per account: a keyed hash of the account id (the id itself never
    appears in a key). '' when signed out (those scripts then use their signed-out keys)."""
    if not current_user.is_authenticated:
        return ''
    secret = str(app.secret_key or '').encode('utf-8')
    digest = hmac.new(secret, f'pb-store:{current_user.id}'.encode('utf-8'), hashlib.sha256).hexdigest()
    return 'a' + digest[:12]


# E10 review fix 1 (privacy): the pending badge and moment lists (session pb_ms, pb_mm) and the XP line (pb_qxp) belong to
# the pupil who earned them. `pb_own` records that pupil's id next to the lists; the lists are dropped when read or written by
# anyone else, and cleared on every login and logout (web and API), so a shared browser never shows the next pupil a score.
_PENDING_LIST_KEYS = ('pb_ms', 'pb_mm', 'pb_qxp')
_PENDING_SESSION_KEYS = _PENDING_LIST_KEYS + ('pb_own',)


def _clear_pending_celebrations():
    """Drop the pending badge and moment lists, the XP line and the owner mark from the session (no-op without a request)."""
    if not has_request_context():
        return
    for key in _PENDING_SESSION_KEYS:
        if key in session:   # (pop on a missing key would mark the session changed)
            session.pop(key, None)


def _pending_owned():
    """True when whatever pending lists the session holds belong to the signed-in viewer. Lists that belong to nobody
    known (no owner mark) or to someone else are cleared, so they are never read."""
    if not any(key in session for key in _PENDING_LIST_KEYS):
        return True
    if current_user.is_authenticated and session.get('pb_own') == current_user.id:
        return True
    _clear_pending_celebrations()
    return False


def _claim_pending():
    """Call before writing a pending list: drop a stranger's lists and mark the rest as the viewer's."""
    _pending_owned()
    if current_user.is_authenticated and session.get('pb_own') != current_user.id:
        session['pb_own'] = current_user.id


@user_logged_in.connect_via(app)
def _clear_pending_on_login(_sender, user=None, **_extra):
    # a login as the same pupil (the email-confirm refresh) keeps their own lists; any other login starts clean
    if session.get('pb_own') != getattr(user, 'id', None):
        _clear_pending_celebrations()


@user_logged_out.connect_via(app)
def _clear_pending_on_logout(_sender, user=None, **_extra):
    _clear_pending_celebrations()
    session.pop('eursc_maths_course', None)
    session.pop('eursc_maths67_course', None)


@user_logged_in.connect_via(app)
def _maths_course_on_login(_sender, user=None, **_extra):
    """A course chosen before signing in is kept for an account that has none; otherwise the account's own choice
    wins and the visitor's is dropped (docs/EURSC_MATHS_S4_S5_PLAN.md, section 17)."""
    chosen = eursc_maths_course.normalize(session.pop('eursc_maths_course', None))
    chosen67 = eursc_maths67.normalize(session.pop('eursc_maths67_course', None))
    g.pop('eursc_maths_course', None)
    g.pop('eursc_maths67_course', None)
    if user is None or (chosen is None and chosen67 is None):
        return
    try:
        with get_db() as conn:
            if chosen and not get_maths_course(conn, user.id):
                set_maths_course(conn, user.id, chosen)
            if chosen67 and not get_maths67_course(conn, user.id):
                set_maths67_course(conn, user.id, chosen67)
    except Exception:  # noqa: BLE001 - a lost choice only means the course question is asked again
        app.logger.exception('could not keep the European School maths course at login')


BADGE_STAGE_FIELDS = ('key', 'title', 'blurb', 'family', 'emoji', 'tier', 'next_title', 'next_how')


def _badge_payload(key, conn=None):
    """What the client needs to celebrate one badge (the fields of models.gamification.badge_display that the stage shows).
    E10 phase 6b: a badge that newly opens a wardrobe item also carries `wardrobe` {id, name, noun} (the badge stage adds the
    line and the Try it on button); nothing is added for a badge that opens nothing."""
    info = badge_display(key)
    payload = {name: info[name] for name in BADGE_STAGE_FIELDS}
    if current_user.is_authenticated:
        try:
            if conn is not None:
                found = zorp_wardrobe.wardrobe_payload(conn, current_user.id, key)
            else:
                with get_db() as own:
                    found = zorp_wardrobe.wardrobe_payload(own, current_user.id, key)
        except Exception:  # the wardrobe line is a bonus: a failure must never hide the badge itself
            found = None
        if found:
            payload['wardrobe'] = found
    return payload


def _note_new_milestones(user_id, keys):
    """Remember badges earned during this request, for delivery in the response (a JSON body or the page being rendered)
    or, failing both, the next page through the session (after_request below)."""
    if not keys or not current_user.is_authenticated or current_user.id != user_id:
        return
    mine = getattr(g, 'pb_new_ms', None)
    if mine is None:
        mine = g.pb_new_ms = []
    for key in keys:
        if key not in mine:
            mine.append(key)
    _note_story_unlock(user_id, keys)


def _note_story_unlock(user_id, keys):
    """E10 phase 8: badges that push the pupil over a story threshold (a count, or a topic master or subject complete badge)
    become one toast moment that offers the first chapter they opened ("Zorp has a new story for you"; Watch or Later, never
    auto-played). Computed here from the earned badges; the badge stage still plays first (the client holds toasts back)."""
    try:
        with get_db() as conn:
            opened = zorp_story.newly_unlocked(zorp_story.earned_keys(conn, user_id), keys)
    except Exception:  # the story offer is a bonus: it must never hide a badge
        return
    if opened:
        _note_moment(user_id, zorp_story.offer_moment(opened[0]))


def _pending_milestone_keys():
    """Badges to show on this page: the short session list (earned on an earlier request that redirected or failed) plus
    this request's own. Emitted once: the session list is cleared as it is read. Cached per request."""
    cached = getattr(g, 'pb_ms_island', None)
    if cached is not None:
        return cached
    keys = []
    carried = session.pop('pb_ms', None) if 'pb_ms' in session and _pending_owned() else None   # (pop on a missing key would mark the session changed)
    for key in (carried or []) + (getattr(g, 'pb_new_ms', None) or []):
        if isinstance(key, str) and key not in keys:
            keys.append(key)
    g.pb_ms_island = keys
    return keys


# E10 phase 5: moments (docs/ZORP_ARRIVAL_AND_CELEBRATIONS_PLAN.md B1, B4, section 11.8). Small dicts, no personal data:
#   {'type': 'level', 'id': 'level:4', 'level': 4, 'pct': 0.4}                  full screen
#   {'type': 'perfect', 'id': 'perfect:<attempt>', 'score': 10, 'total': 10}    full screen
#   {'type': 'toast', 'id': 'toast:<kind>:<n>', 'kind': 'quiz_done', ...}       corner card with a mini Zorp
#   {'type': 'micro', 'id': ..., 'kind': 'daily' | 'xp', ...}                  a sparkle or a "+N XP" float
# They travel like badges: `new_moments` in a JSON body (with the X-PB-Milestones header), the page data island, or the session
# list `pb_mm` for the next page. The client (static/js/celebrate.js -> pbGuide.moments -> static/js/moments.js) plays them.
_PENDING_MOMENTS_MAX = 8
_MOMENT_KEYS = ('type', 'id', 'kind', 'level', 'pct', 'score', 'total', 'wrong', 'points', 'correct', 'url', 'days', 'chapter',
                'count', 'title', 'line')   # 'line': E11 Phase 4, the Close to a badge sentence
# a perfect quiz that earns one of these badges is the badge's story: the badge stage plays alone (the client drops the perfect
# stage and its toast, see _note_quiz_finished)
_PERFECT_BADGE_PREFIXES = ('topic_ninja:', 'topic_master:')
# E11 Phase 1: the first 10/10 ever earns Full marks, whose badge stage is that 10/10's celebration (no second stage)
_PERFECT_BADGE_KEYS = (MILESTONE_PERFECT_1,)
WELCOME_BACK_DAYS = 3   # E11 Phase 1 (plan 2.2): the first study day after this many days away or more brings a Welcome back card
_MOMENT_ID_RE = re.compile(r'^[a-z0-9_:\-]{1,64}$')


def _note_moment(user_id, moment):
    """Remember a moment earned during this request (see the block above). Only for the signed-in pupil it belongs to."""
    if not isinstance(moment, dict) or not current_user.is_authenticated or current_user.id != user_id:
        return
    if not _MOMENT_ID_RE.match(str(moment.get('id') or '')) or moment.get('type') not in ('level', 'perfect', 'toast', 'micro'):
        return
    clean = {k: moment[k] for k in _MOMENT_KEYS if k in moment and isinstance(moment[k], (str, int, float, bool))}
    mine = getattr(g, 'pb_new_moments', None)
    if mine is None:
        mine = g.pb_new_moments = []
    if all(m.get('id') != clean['id'] for m in mine):
        mine.append(clean)


def _pending_moments():
    """Moments to show on this page: the session list (noted on a request that redirected or failed) plus this request's own.
    Emitted once: the session list is cleared as it is read. Cached per request."""
    cached = getattr(g, 'pb_mm_island', None)
    if cached is not None:
        return cached
    out = []
    carried = session.pop('pb_mm', None) if 'pb_mm' in session and _pending_owned() else None
    for m in (carried or []) + (getattr(g, 'pb_new_moments', None) or []):
        if isinstance(m, dict) and m.get('id') and all(o.get('id') != m['id'] for o in out):
            out.append(m)
    g.pb_mm_island = out
    return out


def _quiet_badges_card(conn, moments):
    """E11 Phase 1 (plan 2.4 rule 6): badges awarded quietly from the pupil's history (models.gamification.backfill_quiet_badges)
    are announced once, in one corner card on the next page the pupil looks at ("You already earned ..."), never with stages."""
    if request.endpoint == 'welcome':
        return moments
    keys = quiet_badges_to_announce(conn, current_user.id)
    if not keys:
        return moments
    mark_quiet_badges_announced(conn, current_user.id)
    title = str(badge_display(keys[0]).get('title') or '')[:60]
    return moments + [{'type': 'toast', 'id': f'toast:backfill:{current_day_key()}:{len(keys)}', 'kind': 'backfill',
                       'count': len(keys), 'title': title}]


def _story_catchup(conn, guide_state, moments):
    """E10 phase 8: a pupil who already had enough badges before the story chapters existed is offered the first unlocked chapter
    once, as a toast on an ordinary page (never all at once). Only after the arrival and the app tour are done, never while a tour
    is running, never beside a story offer that this page already carries, and never once any chapter was offered or watched."""
    tours = (guide_state or {}).get('tours') or {}
    if (not (guide_state or {}).get('origin') or not tours.get('app') or (guide_state or {}).get('run')
            or request.endpoint in ('welcome', 'profile_settings')
            or any(m.get('kind') == zorp_story.OFFER_MOMENT_KIND for m in moments)
            or zorp_story.any_story_flag(guide_state)):
        return moments
    n = zorp_story.catchup_chapter(zorp_story.earned_keys(conn, current_user.id), guide_state)
    if not n:
        return moments
    return moments + [zorp_story.offer_moment(n)]


def _your_week(conn, guide_state, moments):
    """E11 Phase 4 (plan 2.1, David's answer 6): on the first visit of a new week, if last week had a study day, a short stage of
    last week (days studied, questions right, best moment). It is offered on every page until the client marks it seen (its id,
    'wk:<year>w<week>', in the guide state), so a page that cannot play it (a question page, a busy beat) loses nothing."""
    if request.endpoint in ('welcome', 'profile_settings') or (guide_state or {}).get('run') or not (guide_state or {}).get('origin'):
        return moments
    key = progress_bits.last_week()[2]
    if ((guide_state or {}).get('rewards') or {}).get(key) or any(m.get('id') == key for m in moments):
        return moments
    week = progress_bits.week_moment(conn, current_user.id)
    return moments + [week] if week else moments


def _note_near_badge(conn, user_id):
    """E11 Phase 4 (plan 2.2): Close to a badge, at most once a day, on the page after a finished quiz. Not beside a new badge (that
    page is already celebrating), and once shown ('near:<day>' in the guide state) not again that day."""
    if not current_user.is_authenticated or current_user.id != user_id or _pending_milestone_keys():
        return
    day = current_day_key().replace('-', '')
    guide = (get_profile_settings(conn, user_id).get('guide') or {})
    if (guide.get('rewards') or {}).get(f'near:{day}'):
        return
    near = progress_bits.near_moment(conn, user_id, day)
    if near:
        _note_moment(user_id, near)


def record_activity_event(conn, user_id, event_type, payload, visibility=VISIBILITY_FOLLOWERS):
    """models.social.record_activity_event, plus the E10 phase 5 level-up check: an event that carries effort points
    (models.gamification.EFFORT_WEIGHTS) is compared against the pupil's lifetime points before it, and a new level becomes
    a `level` moment. Every place that records effort goes through here, so one check covers them all."""
    weight = effort_weight(event_type)
    mine = bool(weight) and has_request_context() and current_user.is_authenticated and current_user.id == user_id
    before = lifetime_effort_xp(conn, user_id) if mine else None
    _record_activity_event_raw(conn, user_id, event_type, payload, visibility)
    if mine:
        g.pb_xp_recorded = getattr(g, 'pb_xp_recorded', 0) + weight
        up = level_up_between(before, before + weight)
        if up:
            _note_moment(user_id, {'type': 'level', 'id': f"level:{up['level']}", 'level': up['level'], 'pct': up['pct']})


@app.context_processor
def inject_nav():
    lesson_meta = None
    view_args = request.view_args or {}

    if request.endpoint == 'topic_page':
        lesson_meta = _lesson_meta_for_topic(
            view_args.get('level'),
            view_args.get('subject'),
            view_args.get('topic'),
        )
        # E11 Phase 4 (plan 4.3): the topic's mastery path for the chips and the quiz bar (lesson-progress.js), signed-in pupils only
        if lesson_meta and lesson_meta.get('quizUrl') and current_user.is_authenticated:
            with get_db() as conn:
                lesson_meta['path'] = progress_bits.path(conn, current_user.id, lesson_meta['level'], lesson_meta['subject'],
                                                         lesson_meta['topic'])
    elif request.endpoint in (
        'lesson_mcq_results',
        'lesson_mcq_quiz',
        'lesson_mcq_question',
    ):
        lesson_meta = _lesson_meta_for_topic(
            view_args.get('level'),
            view_args.get('subject'),
            view_args.get('topic'),
            quiz_review=request.endpoint == 'lesson_mcq_results',
        )
    elif request.endpoint == 'view_quiz_attempt':
        lesson_meta = getattr(g, 'lesson_meta', None)

    assist_on = lesson_assist_enabled() and lesson_meta is not None
    lesson_progress_on = assist_on and not (lesson_meta or {}).get('quizReview')
    buddy_page = None
    from_path = _buddy_page_from_location(
        request.path,
        request.query_string.decode() if request.query_string else '',
    )
    if from_path:
        buddy_page = {
            'level': from_path[0],
            'subject': from_path[1],
            'topic': from_path[2],
        }
    else:
        resolved_page = _resolve_buddy_path(
            view_args.get('level'),
            view_args.get('subject'),
            view_args.get('topic'),
        )
        if not resolved_page and request.endpoint == 'index':
            resolved_page = _resolve_buddy_path(
                request.args.get('level'),
                request.args.get('subject'),
                request.args.get('topic'),
            )
        if resolved_page:
            buddy_page = {
                'level': resolved_page[0],
                'subject': resolved_page[1],
                'topic': resolved_page[2],
            }
    unread_notifications = 0
    buddy_prompt = None
    viewer_xp = None
    viewer_level = None
    teacher_enabled = False
    nav_tab = _resolve_nav_tab(request.endpoint)
    nav_avatar = None
    sound_enabled = False
    theme_preference = THEME_SYSTEM
    motion_preference = MOTION_SYSTEM
    zorp_sound = ZORP_SOUND_OFF
    celebration_mode = CELEBRATION_FULL
    perfect_as_card = False
    guide_state = {'v': 1, 'origin': False, 'tours': {}, 'rewards': {}, 'run': None}
    guide_json_persisted = False
    tour_in_class = False
    nav_streak = 0
    xp_progress = None
    tab_badges = {}
    buddy_look = {}
    pb_new_milestones = []
    pb_new_moments = []
    if current_user.is_authenticated:
        with get_db() as conn:
            unread_notifications = count_unread_notifications(conn, current_user.id)
            viewer_xp = weekly_effort_xp(conn, current_user.id)
            lifetime_xp = lifetime_effort_xp(conn, current_user.id)
            xp_progress = xp_level_progress(lifetime_xp)
            viewer_level = xp_progress['level']
            profile_settings = get_profile_settings(conn, current_user.id)
            nav_avatar = profile_settings.get('avatar') or dict(DEFAULT_AVATAR)
            sound_enabled = bool(profile_settings.get('sound_enabled', False))
            theme_preference = normalize_theme_preference(
                profile_settings.get('theme_preference', THEME_SYSTEM)
            )
            motion_preference = normalize_motion_preference(
                profile_settings.get('motion_preference', MOTION_SYSTEM)
            )
            zorp_sound = normalize_zorp_sound(
                profile_settings.get('zorp_sound', ZORP_SOUND_OFF)
            )
            celebration_mode = normalize_celebration_mode(profile_settings.get('celebration_mode'))
            perfect_as_card = bool(profile_settings.get('perfect_as_card'))
            guide_state = profile_settings.get('guide') or guide_state
            guide_json_persisted = bool(profile_settings.get('guide_json_persisted'))
            if not (guide_state.get('tours') or {}).get('app') or guide_state.get('run'):
                # E10 phase 6: the app tour has a Classes stop only for a pupil who is in a class (asked only while the tour is due)
                tour_in_class = bool(list_classes_for_student(conn, current_user.id))
            streak = get_study_streak(conn, current_user.id)
            nav_streak = int(streak.get('current') or 0)
            teacher_enabled = teacher_is_enabled(conn, current_user.id)
            tab_badges = {
                'qotd_unanswered': get_user_attempt(conn, current_user.id, current_day_key()) is None,
                'pending_challenges': count_actionable_challenges(conn, current_user.id),
                'streak_at_risk': study_streak_at_risk(conn, current_user.id),
            }
            page_level = page_subject = page_topic = None
            if buddy_page:
                page_level = buddy_page['level']
                page_subject = buddy_page['subject']
                page_topic = buddy_page['topic']
            quiz_runner_mode_now = request.endpoint in _QUIZ_RUNNER_ENDPOINTS
            # /welcome is the only other place that renders with hide_study_buddy=True
            # (set as a render_template kwarg by the welcome() view itself, so it isn't
            # known here) -- the aside doesn't render on either page, so skip building
            # the prompt/task_mark there too. The pending badge list (E10 phase 4) is held back only on quiz
            # question pages; results pages and /welcome emit it.
            skip_buddy_prompt = quiz_runner_mode_now or request.endpoint == 'welcome'
            if skip_buddy_prompt:
                buddy_prompt = None
            else:
                raw_prompt = build_buddy_prompt(
                    conn,
                    current_user.id,
                    topic_label_fn=_topic_label,
                    current_level=page_level,
                    current_subject=page_subject,
                    current_topic=page_topic,
                )
                buddy_prompt = _serialize_buddy_prompt(raw_prompt)
            # E10 phase 6b: the pupil's own wardrobe choice wins; a pupil who never chose keeps the automatic look
            buddy_look = zorp_wardrobe.outfit_look(conn, current_user.id, profile_settings.get('zorp_outfit_json'))
            if buddy_look is None:
                buddy_look = zorp_kit.live_look(latest_pose_milestone(conn, current_user.id))
            # the celebrations gallery (dev only, preview mode) never takes the pupil's own waiting celebrations
            if (not quiz_runner_mode_now or _quiz_results_now()) and _pending_may_emit() and request.endpoint != 'celebrations_gallery':
                pb_new_milestones = [_badge_payload(k, conn) for k in _pending_milestone_keys()[:_PENDING_MILESTONES_MAX]]
                pb_new_moments = _pending_moments()[:_PENDING_MOMENTS_MAX]
                pb_new_moments = _story_catchup(conn, guide_state, pb_new_moments)
                pb_new_moments = _quiet_badges_card(conn, pb_new_moments)
                pb_new_moments = _your_week(conn, guide_state, pb_new_moments)
    return {
        'nav_endpoint': request.endpoint,
        'lesson_meta': lesson_meta,
        'lesson_assist_enabled': assist_on,
        'lesson_progress_enabled': lesson_progress_on,
        'csrf_token': _csrf_token,
        'pb_store_ns': _storage_ns(),
        'unread_notifications': unread_notifications,
        'buddy_page': buddy_page,
        'buddy_prompt': buddy_prompt,
        'buddy_look': buddy_look,
        'pb_new_milestones': pb_new_milestones,
        'pb_new_moments': pb_new_moments,
        'quiz_results_mode': _quiz_results_now(),
        'viewer_xp': viewer_xp,
        'viewer_level': viewer_level,
        'xp_progress': xp_progress,
        'nav_tab': nav_tab,
        'nav_avatar': nav_avatar,
        'sound_enabled': sound_enabled,
        'theme_preference': theme_preference,
        'motion_preference': motion_preference,
        'zorp_sound': zorp_sound,
        'celebration_mode': celebration_mode,
        'perfect_as_card': perfect_as_card,
        'guide_state': guide_state,
        'tour_in_class': tour_in_class,
        'guide_json_persisted': guide_json_persisted,
        'nav_streak': nav_streak,
        'teacher_enabled': teacher_enabled,
        'tab_badges': tab_badges,
        'quiz_runner_mode': request.endpoint in _QUIZ_RUNNER_ENDPOINTS,
        'guide_preview_mode': False,
        'guide_milestones': _GUIDE_MILESTONES,
        'email_verified': bool(getattr(current_user, 'email_verified', False))
        if current_user.is_authenticated
        else True,
        'privacy_contact_email': privacy_contact_email(),
        'csp_nonce': getattr(g, 'csp_nonce', ''),
        'hide_study_buddy': False,
    }


def _is_python_lesson_page():
    view_args = request.view_args or {}
    return (
        request.endpoint == 'topic_page'
        and view_args.get('level') == 'gcse'
        and view_args.get('subject') == 'cs'
        and view_args.get('topic') == 'python_programming'
    )


@app.after_request
def deliver_new_milestones(response):
    """Badges and moments earned during this request reach the pupil as soon as they can (E10 phases 4 and 5, plan 6.3).

    * A successful JSON object response gets `new_milestones` (display data for each badge) and `new_moments` (levels, perfect
      quizzes, toasts) and the header `X-PB-Milestones` (static/js/celebrate.js reads it for any fetch and plays them).
    * A page that was rendered already carried them in its data islands (`_pending_milestone_keys`, `_pending_moments`).
    * Anything else (a redirect after a form post, an error, a non-object body) keeps them in short session lists
      that the next page emits once and clears. Only badge keys and the small moment dicts are stored, no personal data.
    """
    keys = [] if getattr(g, 'pb_ms_island', None) is not None else (getattr(g, 'pb_new_ms', None) or [])
    moments = [] if getattr(g, 'pb_mm_island', None) is not None else (getattr(g, 'pb_new_moments', None) or [])
    if not keys and not moments:
        return response
    # E10 review fix 3: a fetch made from a quiz question page sends X-PB-Quiz (static/js/celebrate.js), because that page stays
    # quiet; the badges and moments are then kept for the results page instead of being sent in an answer the client would drop.
    from_quiz_question = request.headers.get('X-PB-Quiz') == '1'
    if (
        200 <= response.status_code < 300
        and response.mimetype == 'application/json'
        and not response.direct_passthrough
        and not from_quiz_question
    ):
        try:
            body = json.loads(response.get_data(as_text=True))
        except (TypeError, ValueError):
            body = None
        if isinstance(body, dict) and 'new_milestones' not in body and 'new_moments' not in body:
            if keys:
                body['new_milestones'] = [_badge_payload(k) for k in keys]
            if moments:
                body['new_moments'] = moments[:_PENDING_MOMENTS_MAX]
            response.set_data(json.dumps(body))
            response.headers['X-PB-Milestones'] = str(len(keys) + len(moments))
            g.pb_new_ms = []
            g.pb_new_moments = []
            return response
    if keys or moments:
        _claim_pending()
    if keys:
        pending = [k for k in (session.get('pb_ms') or []) if isinstance(k, str)]
        for key in keys:
            if key not in pending:
                pending.append(key)
        session['pb_ms'] = pending[-_PENDING_MILESTONES_MAX:]
        g.pb_new_ms = []
    if moments:
        held = [m for m in (session.get('pb_mm') or []) if isinstance(m, dict)]
        for m in moments:
            if all(h.get('id') != m.get('id') for h in held):
                held.append(m)
        session['pb_mm'] = held[-_PENDING_MOMENTS_MAX:]
        g.pb_new_moments = []
    return response


@app.after_request
def apply_csp(response):
    nonce = getattr(g, 'csp_nonce', None) or secrets.token_urlsafe(16)
    # script-src: no 'unsafe-inline'. Remaining inline scripts (if any) must carry this nonce.
    # 'unsafe-eval' / 'wasm-unsafe-eval' stay for MathJax and Pyodide (accepted S2 exception).
    # style-src keeps 'unsafe-inline' for lesson SVG/presentation attributes.
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        f"script-src 'self' 'nonce-{nonce}' 'unsafe-eval' 'wasm-unsafe-eval'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: https:; "
        "font-src 'self'; "
        "connect-src 'self'; "
        "worker-src 'self' blob:; "
        "manifest-src 'self'; "
        "frame-src 'none'; "
        "object-src 'none'; "
        "base-uri 'self'"
    )
    if _is_python_lesson_page():
        # SharedArrayBuffer (blocking stdin in the Pyodide worker) needs cross-origin isolation.
        response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
        response.headers['Cross-Origin-Embedder-Policy'] = 'credentialless'
    return response


@app.after_request
def apply_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Permissions-Policy'] = (
        'geolocation=(), microphone=(), camera=(), interest-cohort=()'
    )
    response.headers['X-Frame-Options'] = 'DENY'
    if request.is_secure or _secure_cookies:
        response.headers['Strict-Transport-Security'] = 'max-age=86400; includeSubDomains'
    return response


@app.after_request
def apply_cors(response):
    """Allow configured browser origins to call /api/* (native wrappers, local dev)."""
    if not _is_api_path():
        return response
    origins = _cors_origins()
    if not origins:
        return response
    origin = request.headers.get('Origin')
    if origin and origin in origins:
        response.headers['Access-Control-Allow-Origin'] = origin
        response.headers['Access-Control-Allow-Credentials'] = 'true'
        response.headers['Access-Control-Allow-Headers'] = (
            'Authorization, Content-Type, Accept, X-Requested-With'
        )
        response.headers['Access-Control-Allow-Methods'] = (
            'GET, POST, PATCH, PUT, DELETE, OPTIONS'
        )
        response.headers['Vary'] = 'Origin'
    return response


@app.before_request
def handle_cors_preflight():
    if request.method != 'OPTIONS' or not _is_api_path():
        return None
    origins = _cors_origins()
    origin = request.headers.get('Origin')
    if not origins:
        return Response('', status=405)
    if origin not in origins:
        return Response('', status=403)
    response = Response('', status=204)
    response.headers['Access-Control-Allow-Origin'] = origin
    response.headers['Access-Control-Allow-Credentials'] = 'true'
    response.headers['Access-Control-Allow-Headers'] = (
        'Authorization, Content-Type, Accept, X-Requested-With'
    )
    response.headers['Access-Control-Allow-Methods'] = (
        'GET, POST, PATCH, PUT, DELETE, OPTIONS'
    )
    response.headers['Access-Control-Max-Age'] = '86400'
    response.headers['Vary'] = 'Origin'
    return response


## Database functions:

def _db_path():
    override = (os.environ.get('PB_DB_PATH') or '').strip()
    if override:
        return override
    # Smoke / CI: never touch the developer SQLite file.
    if os.environ.get('PB_TESTING') == '1':
        sticky = (os.environ.get('PB_TEST_DB_PATH') or '').strip()
        if sticky:
            return sticky
        import tempfile
        path = os.path.join(tempfile.gettempdir(), f'pb_smoke_{os.getpid()}.db')
        os.environ['PB_TEST_DB_PATH'] = path
        return path
    return os.path.join(app.root_path, 'data', 'quicktest.db')


def get_db():
    """Return a request-scoped SQLite connection (closed on teardown).

    Outside a request context (startup / scripts), returns a fresh connection;
    callers must close it (``with get_db() as conn`` still commits/rolls back;
    use ``closing`` or explicit ``close()`` when not using request scope).
    """
    try:
        from flask import g, has_app_context
        if has_app_context() and hasattr(g, 'db') and g.db is not None:
            return g.db
        use_g = has_app_context()
    except Exception:
        use_g = False

    db_path = _db_path()
    parent = os.path.dirname(db_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute('PRAGMA journal_mode=WAL')
        conn.execute('PRAGMA busy_timeout=30000')
        conn.execute('PRAGMA foreign_keys=ON')
    except sqlite3.Error:
        pass
    if use_g:
        from flask import g
        g.db = conn
    return conn


@app.teardown_appcontext
def _close_db(exception=None):
    from flask import g
    conn = g.pop('db', None)
    if conn is not None:
        try:
            conn.close()
        except sqlite3.Error:
            pass

def _seed_lesson_step_awards(conn):
    """One-time (E10 review fix 5): steps already complete when the lesson_step_awards ledger arrived have earned their points."""
    for row in conn.execute(
        'SELECT user_id, level, subject, topic, section_key, completed_keys_json, step_total, updated_at FROM lesson_progress'
    ).fetchall():
        try:
            done = json.loads(row['completed_keys_json'] or '[]')
        except (TypeError, ValueError):
            done = []
        if not isinstance(done, list):
            done = []
        for key in valid_lesson_step_keys(row['level'], row['subject'], row['topic'], done + [row['section_key']], row['step_total']):
            conn.execute(
                'INSERT OR IGNORE INTO lesson_step_awards (user_id, level, subject, topic, step_key, awarded_at) VALUES (?, ?, ?, ?, ?, ?)',
                (row['user_id'], row['level'], row['subject'], row['topic'], key, row['updated_at']),
            )
    conn.commit()


with get_db() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS quicktest_sessions (
            session_id TEXT PRIMARY KEY,
            data TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS lesson_assist_usage (
            day TEXT NOT NULL,
            client_key TEXT NOT NULL,
            count INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (day, client_key)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            handle TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_login_at TEXT,
            is_active INTEGER NOT NULL DEFAULT 1,
            email_verified_at TEXT
        )
    """)
    user_cols = {
        row[1] for row in conn.execute('PRAGMA table_info(users)').fetchall()
    }
    if 'email_verified_at' not in user_cols:
        conn.execute('ALTER TABLE users ADD COLUMN email_verified_at TEXT')
    conn.execute("""
        CREATE TABLE IF NOT EXISTS saved_problems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            mode TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            problem_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_saved_problems_user
        ON saved_problems (user_id, created_at DESC)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS lesson_progress (
            user_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            section_key TEXT NOT NULL,
            section_label TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL,
            PRIMARY KEY (user_id, level, subject, topic),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_lesson_progress_user
        ON lesson_progress (user_id, updated_at DESC)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            answers_json TEXT NOT NULL,
            problems_json TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_quiz_attempts_user
        ON quiz_attempts (user_id, created_at DESC)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS generator_mcq_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            mode TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            user_answer TEXT NOT NULL,
            correct_answer TEXT NOT NULL,
            correct INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            attempt_group_id TEXT,
            part_index INTEGER,
            part_total INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_generator_mcq_attempts_user
        ON generator_mcq_attempts (user_id, created_at DESC)
    """)
    mcq_cols = {
        row[1] for row in conn.execute('PRAGMA table_info(generator_mcq_attempts)').fetchall()
    }
    if 'attempt_group_id' not in mcq_cols:
        conn.execute('ALTER TABLE generator_mcq_attempts ADD COLUMN attempt_group_id TEXT')
    if 'part_index' not in mcq_cols:
        conn.execute('ALTER TABLE generator_mcq_attempts ADD COLUMN part_index INTEGER')
    if 'part_total' not in mcq_cols:
        conn.execute('ALTER TABLE generator_mcq_attempts ADD COLUMN part_total INTEGER')
    if 'score' not in mcq_cols:
        conn.execute('ALTER TABLE generator_mcq_attempts ADD COLUMN score INTEGER')
    if 'score_total' not in mcq_cols:
        conn.execute('ALTER TABLE generator_mcq_attempts ADD COLUMN score_total INTEGER')
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_generator_mcq_attempts_group
        ON generator_mcq_attempts (user_id, attempt_group_id)
    """)
    quiz_cols = {
        row[1] for row in conn.execute('PRAGMA table_info(quiz_attempts)').fetchall()
    }
    if 'problems_json' not in quiz_cols:
        conn.execute('ALTER TABLE quiz_attempts ADD COLUMN problems_json TEXT')
    if 'is_retry' not in quiz_cols:
        # 2026-11-08 (E10 phase 6): Retry wrong ones runs are marked, so statistics count full quizzes only. Older rows stay 0.
        conn.execute('ALTER TABLE quiz_attempts ADD COLUMN is_retry INTEGER NOT NULL DEFAULT 0')
    if 'is_quicktest' not in quiz_cols:
        # 2026-11-11 (E11 Phase 4): Quick Tests are marked, so the Full marks line counts lesson quizzes only. Older rows: a Quick Test
        # saves each answer as an object ({"user_answer": ..., "correct": ...}), a lesson quiz as plain text, so the answers tell them apart.
        conn.execute('ALTER TABLE quiz_attempts ADD COLUMN is_quicktest INTEGER NOT NULL DEFAULT 0')
        conn.execute("UPDATE quiz_attempts SET is_quicktest = 1 WHERE answers_json LIKE '[{%'")
    lesson_cols = {
        row[1] for row in conn.execute('PRAGMA table_info(lesson_progress)').fetchall()
    }
    if 'completed_keys_json' not in lesson_cols:
        conn.execute(
            'ALTER TABLE lesson_progress ADD COLUMN completed_keys_json TEXT NOT NULL DEFAULT \'[]\''
        )
    if 'step_total' not in lesson_cols:
        conn.execute(
            'ALTER TABLE lesson_progress ADD COLUMN step_total INTEGER NOT NULL DEFAULT 0'
        )
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_profile_settings (
            user_id INTEGER PRIMARY KEY,
            profile_visibility TEXT NOT NULL DEFAULT 'followers_only',
            show_member_since INTEGER NOT NULL DEFAULT 1,
            show_last_topic INTEGER NOT NULL DEFAULT 0,
            show_last_activity INTEGER NOT NULL DEFAULT 0,
            show_lesson_progress INTEGER NOT NULL DEFAULT 0,
            show_quiz_stats INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_activity_summary (
            user_id INTEGER PRIMARY KEY,
            last_topic_level TEXT,
            last_topic_subject TEXT,
            last_topic_topic TEXT,
            last_topic_label TEXT,
            last_topic_at TEXT,
            last_activity_type TEXT,
            last_activity_level TEXT,
            last_activity_subject TEXT,
            last_activity_topic TEXT,
            last_activity_label TEXT,
            last_activity_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS follows (
            follower_id INTEGER NOT NULL,
            following_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            PRIMARY KEY (follower_id, following_id),
            FOREIGN KEY (follower_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (following_id) REFERENCES users(id) ON DELETE CASCADE,
            CHECK (follower_id != following_id)
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_follows_following
        ON follows (following_id)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_activity_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            payload_json TEXT NOT NULL DEFAULT '{}',
            visibility TEXT NOT NULL DEFAULT 'followers_only',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_activity_events_user_created
        ON user_activity_events (user_id, created_at DESC)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS shared_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            mode TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            problem_json TEXT NOT NULL,
            visibility TEXT NOT NULL DEFAULT 'followers_only',
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_shared_questions_user
        ON shared_questions (user_id, created_at DESC)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS question_suggestions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            recipient_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            mode TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            problem_json TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            read_at TEXT,
            FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (recipient_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_suggestions_recipient
        ON question_suggestions (recipient_id, status, created_at DESC)
    """)
    profile_cols = {
        row[1] for row in conn.execute('PRAGMA table_info(user_profile_settings)').fetchall()
    }
    for col, ddl in (
        ('show_shared_questions', 'INTEGER NOT NULL DEFAULT 1'),
        ('auto_share_quiz', 'INTEGER NOT NULL DEFAULT 0'),
        ('auto_share_lesson', 'INTEGER NOT NULL DEFAULT 0'),
        ('default_share_visibility', "TEXT NOT NULL DEFAULT 'followers_only'"),
        ('show_study_streak', 'INTEGER NOT NULL DEFAULT 0'),
        ('show_milestones', 'INTEGER NOT NULL DEFAULT 0'),
        ('email_weekly_digest', 'INTEGER NOT NULL DEFAULT 0'),
        ('avatar_json', "TEXT NOT NULL DEFAULT ''"),
        ('show_accuracy_leaderboard', 'INTEGER NOT NULL DEFAULT 1'),
        ('sound_enabled', 'INTEGER NOT NULL DEFAULT 0'),
        ('theme_preference', "TEXT NOT NULL DEFAULT 'system'"),
        ('motion_preference', "TEXT NOT NULL DEFAULT 'system'"),
        ('zorp_sound', "TEXT NOT NULL DEFAULT 'off'"),
        ('guide_json', "TEXT NOT NULL DEFAULT '{}'"),
        ('zorp_outfit_json', "TEXT NOT NULL DEFAULT ''"),   # E10 phase 6b: Zorp's wardrobe choice ('' = never chose)
        ('celebration_mode', "TEXT NOT NULL DEFAULT 'full'"),   # E11 Phase 1: full, big or small (models.social)
        ('perfect_as_card', 'INTEGER NOT NULL DEFAULT 0'),     # E11 Phase 1: the 10/10 stage as a corner card
    ):
        if col not in profile_cols:
            conn.execute(f'ALTER TABLE user_profile_settings ADD COLUMN {col} {ddl}')
    conn.execute("""
        CREATE TABLE IF NOT EXISTS schema_migrations (
            name TEXT PRIMARY KEY,
            applied_at TEXT NOT NULL
        )
    """)
    migrated = {
        row[0] for row in conn.execute('SELECT name FROM schema_migrations').fetchall()
    }
    if 's0_high_privacy_defaults' not in migrated:
        conn.execute(
            '''
            UPDATE user_profile_settings
            SET profile_visibility = 'followers_only',
                show_last_topic = 0,
                show_last_activity = 0,
                show_lesson_progress = 0,
                show_quiz_stats = 0
            '''
        )
        conn.execute(
            "INSERT INTO schema_migrations (name, applied_at) VALUES (?, datetime('now'))",
            ('s0_high_privacy_defaults',),
        )
    if 'lesson_progress_step_totals' not in migrated:
        from models.lesson_steps import lesson_step_total

        rows = conn.execute(
            '''
            SELECT level, subject, topic
            FROM lesson_progress
            WHERE step_total <= 0
            '''
        ).fetchall()
        for row in rows:
            total = lesson_step_total(row['level'], row['subject'], row['topic'])
            if total > 0:
                conn.execute(
                    '''
                    UPDATE lesson_progress
                    SET step_total = ?
                    WHERE level = ? AND subject = ? AND topic = ?
                    ''',
                    (total, row['level'], row['subject'], row['topic']),
                )
        conn.execute(
            "INSERT INTO schema_migrations (name, applied_at) VALUES (?, datetime('now'))",
            ('lesson_progress_step_totals',),
        )
    # 2026-11-08 (E10 review fix 5): which lesson steps have earned effort points. Kept apart from lesson_progress so that clearing
    # the bookmark and redoing the lesson earns nothing again. Personal data: in the export, erased with the account (cascade).
    conn.execute("""
        CREATE TABLE IF NOT EXISTS lesson_step_awards (
            user_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            step_key TEXT NOT NULL,
            awarded_at TEXT NOT NULL,
            PRIMARY KEY (user_id, level, subject, topic, step_key),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    if 'lesson_step_awards_seed' not in migrated:
        _seed_lesson_step_awards(conn)
        conn.execute(
            "INSERT INTO schema_migrations (name, applied_at) VALUES (?, datetime('now'))",
            ('lesson_step_awards_seed',),
        )
    conn.execute("""
        CREATE TABLE IF NOT EXISTS email_digest_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            week_key TEXT NOT NULL,
            status TEXT NOT NULL,
            error_message TEXT NOT NULL DEFAULT '',
            sent_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_email_digest_log_user_week
        ON email_digest_log (user_id, week_key)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_streaks (
            user_id INTEGER PRIMARY KEY,
            current_streak INTEGER NOT NULL DEFAULT 0,
            longest_streak INTEGER NOT NULL DEFAULT 0,
            last_active_date TEXT,
            freeze_available INTEGER NOT NULL DEFAULT 1,
            freeze_week_key TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    streak_cols = {
        row[1] for row in conn.execute('PRAGMA table_info(user_streaks)').fetchall()
    }
    if 'freeze_available' not in streak_cols:
        conn.execute(
            'ALTER TABLE user_streaks ADD COLUMN freeze_available INTEGER NOT NULL DEFAULT 1'
        )
    if 'freeze_week_key' not in streak_cols:
        conn.execute('ALTER TABLE user_streaks ADD COLUMN freeze_week_key TEXT')
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_streak_freezes (
            user_id INTEGER NOT NULL,
            freeze_date TEXT NOT NULL,
            used_at TEXT NOT NULL,
            PRIMARY KEY (user_id, freeze_date),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_study_days (
            user_id INTEGER NOT NULL,
            study_date TEXT NOT NULL,
            PRIMARY KEY (user_id, study_date),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_milestones (
            user_id INTEGER NOT NULL,
            milestone_key TEXT NOT NULL,
            earned_at TEXT NOT NULL,
            PRIMARY KEY (user_id, milestone_key),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            notification_type TEXT NOT NULL,
            payload_json TEXT NOT NULL DEFAULT '{}',
            read_at TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_notifications_user_created
        ON user_notifications (user_id, created_at DESC)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_problem_queues (
            user_id INTEGER NOT NULL,
            queue_key TEXT NOT NULL,
            queue_json TEXT NOT NULL DEFAULT '[]',
            queue_index INTEGER NOT NULL DEFAULT 0,
            variant_name TEXT,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (user_id, queue_key),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_revision_queue (
            user_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            priority REAL NOT NULL DEFAULT 0,
            reason TEXT,
            due_at TEXT NOT NULL,
            last_synced_at TEXT NOT NULL,
            last_completed_at TEXT,
            created_at TEXT NOT NULL,
            PRIMARY KEY (user_id, level, subject, topic),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_user_revision_queue_due
        ON user_revision_queue (user_id, due_at)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_wrong_answer_reflections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL DEFAULT 'foundational',
            source TEXT NOT NULL,
            attempt_id INTEGER,
            prompt_type TEXT,
            reflection_text TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (attempt_id) REFERENCES generator_mcq_attempts(id) ON DELETE SET NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_user_wrong_answer_reflections_user
        ON user_wrong_answer_reflections (user_id, id DESC)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_user_wrong_answer_reflections_prompt
        ON user_wrong_answer_reflections (user_id, prompt_type, id DESC)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS problem_cohort_stats (
            problem_key TEXT PRIMARY KEY,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            total_attempts INTEGER NOT NULL DEFAULT 0,
            wrong_attempts INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_problem_cohort_stats_topic
        ON problem_cohort_stats (level, subject, topic)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_revision_plans (
            user_id INTEGER PRIMARY KEY,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            exam_date TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_blocks (
            blocker_id INTEGER NOT NULL,
            blocked_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            PRIMARY KEY (blocker_id, blocked_id),
            FOREIGN KEY (blocker_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (blocked_id) REFERENCES users(id) ON DELETE CASCADE,
            CHECK (blocker_id != blocked_id)
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_user_blocks_blocked
        ON user_blocks (blocked_id)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reporter_id INTEGER NOT NULL,
            reported_user_id INTEGER,
            report_type TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT '',
            context_json TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL,
            resolved_at TEXT,
            FOREIGN KEY (reporter_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    report_cols = {
        row[1] for row in conn.execute('PRAGMA table_info(user_reports)').fetchall()
    }
    if 'resolved_at' not in report_cols:
        conn.execute('ALTER TABLE user_reports ADD COLUMN resolved_at TEXT')
    conn.execute("""
        CREATE TABLE IF NOT EXISTS rate_limit_buckets (
            bucket_key TEXT NOT NULL,
            window_start TEXT NOT NULL,
            count INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT,
            PRIMARY KEY (bucket_key, window_start)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS api_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token_hash TEXT NOT NULL UNIQUE,
            label TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            last_used_at TEXT,
            expires_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_api_tokens_user
        ON api_tokens (user_id, created_at DESC)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS quiz_challenges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            creator_id INTEGER NOT NULL,
            opponent_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            seed INTEGER NOT NULL,
            problems_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            creator_score INTEGER,
            opponent_score INTEGER,
            creator_answers_json TEXT,
            opponent_answers_json TEXT,
            creator_completed_at TEXT,
            opponent_completed_at TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (creator_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (opponent_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_quiz_challenges_users
        ON quiz_challenges (creator_id, opponent_id, created_at DESC)
    """)
    challenge_cols = {
        row[1] for row in conn.execute('PRAGMA table_info(quiz_challenges)').fetchall()
    }
    if 'creator_answers_json' not in challenge_cols:
        conn.execute('ALTER TABLE quiz_challenges ADD COLUMN creator_answers_json TEXT')
    if 'opponent_answers_json' not in challenge_cols:
        conn.execute('ALTER TABLE quiz_challenges ADD COLUMN opponent_answers_json TEXT')
    conn.execute("""
        CREATE TABLE IF NOT EXISTS study_pairs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_low_id INTEGER NOT NULL,
            user_high_id INTEGER NOT NULL,
            invited_by_id INTEGER NOT NULL,
            to_user_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            activated_at TEXT,
            ended_at TEXT,
            FOREIGN KEY (user_low_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (user_high_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (invited_by_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (to_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_study_pairs_users
        ON study_pairs (user_low_id, user_high_id, status)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS qotd_attempts (
            user_id INTEGER NOT NULL,
            day_key TEXT NOT NULL,
            correct INTEGER NOT NULL,
            answer TEXT NOT NULL,
            answered_at TEXT NOT NULL,
            PRIMARY KEY (user_id, day_key),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    # the track (course) of the question answered; NULL for the site-wide question of the days before tracks
    qotd_cols = {row[1] for row in conn.execute('PRAGMA table_info(qotd_attempts)').fetchall()}
    if 'track' not in qotd_cols:
        conn.execute('ALTER TABLE qotd_attempts ADD COLUMN track TEXT')
    # Each track's question of the day, frozen on first use (models.qotd.daily_question): not personal data.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS qotd_track_questions (
            day_key TEXT NOT NULL,
            track TEXT NOT NULL,
            payload TEXT NOT NULL,
            created_at TEXT NOT NULL,
            PRIMARY KEY (day_key, track)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS password_reset_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token_hash TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            used_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS email_verification_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token_hash TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            used_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS deleted_handles (
            handle TEXT PRIMARY KEY COLLATE NOCASE,
            deleted_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS login_lockouts (
            user_id INTEGER PRIMARY KEY,
            fail_count INTEGER NOT NULL DEFAULT 0,
            locked_until TEXT,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS teacher_profiles (
            user_id INTEGER PRIMARY KEY,
            enabled_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            level TEXT,
            subject TEXT,
            org_id INTEGER,
            join_code TEXT NOT NULL UNIQUE,
            join_code_rotated_at TEXT NOT NULL,
            created_at TEXT NOT NULL,
            archived_at TEXT,
            FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_classes_teacher
        ON classes (teacher_id)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS class_memberships (
            class_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            joined_at TEXT NOT NULL,
            removed_at TEXT,
            removed_by_teacher_id INTEGER,
            PRIMARY KEY (class_id, student_id),
            FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
            FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (removed_by_teacher_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_class_memberships_student
        ON class_memberships (student_id)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_class_memberships_class_status
        ON class_memberships (class_id, status)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS class_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER NOT NULL,
            teacher_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            mode TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            problems_json TEXT NOT NULL,
            question_count INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
            FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_class_assignments_class
        ON class_assignments (class_id)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS class_assignment_recipients (
            assignment_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            answers_json TEXT,
            score INTEGER,
            completed_at TEXT,
            PRIMARY KEY (assignment_id, student_id),
            FOREIGN KEY (assignment_id) REFERENCES class_assignments(id) ON DELETE CASCADE,
            FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_class_assignment_recipients_student
        ON class_assignment_recipients (student_id)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS class_assignment_previews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_id INTEGER NOT NULL,
            class_id INTEGER NOT NULL,
            level TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            mode TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            problems_json TEXT NOT NULL,
            question_count INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_class_assignment_previews_teacher
        ON class_assignment_previews (teacher_id, created_at)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_class_assignments_teacher
        ON class_assignments (teacher_id)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS class_invites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER NOT NULL,
            teacher_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            responded_at TEXT,
            UNIQUE (class_id, student_id),
            FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
            FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_class_invites_student_status
        ON class_invites (student_id, status)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_class_invites_class_status
        ON class_invites (class_id, status)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS class_audit_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER NOT NULL,
            actor_id INTEGER,
            action TEXT NOT NULL,
            subject_handle TEXT,
            meta_json TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
            FOREIGN KEY (actor_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_class_audit_class
        ON class_audit_events (class_id, id)
    """)
    # E11 Phase 1 (docs/BADGES_AND_CELEBRATIONS_PLAN.md 2.4 rule 6): badges awarded quietly from history carry quiet = 1 until the
    # pupil's next page announces them in one corner card (then 2). Full marks is back-filled once, for 10/10s already on record.
    milestone_cols = {row[1] for row in conn.execute('PRAGMA table_info(user_milestones)').fetchall()}
    if 'quiet' not in milestone_cols:
        conn.execute('ALTER TABLE user_milestones ADD COLUMN quiet INTEGER NOT NULL DEFAULT 0')
    if 'e11_backfill_perfect_1' not in migrated:
        backfill_quiet_badges(conn, (MILESTONE_PERFECT_1,))
        conn.execute(
            "INSERT INTO schema_migrations (name, applied_at) VALUES (?, datetime('now'))",
            ('e11_backfill_perfect_1',),
        )
    # E11 Phase 2: the new badges that history already earns, quietly, with one corner card (David's answer 3)
    if 'e11_backfill_phase2' not in migrated:
        backfill_quiet_badges(conn, PHASE2_BACKFILL_KEYS)
        conn.execute(
            "INSERT INTO schema_migrations (name, applied_at) VALUES (?, datetime('now'))",
            ('e11_backfill_phase2',),
        )
    ensure_system_bot(conn)
    ensure_lesson_search_index(conn)
    conn.commit()

login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access that page.'
login_manager.login_message_category = 'error'


@login_manager.unauthorized_handler
def _unauthorized():
    if request.path.startswith('/api/'):
        return jsonify({'ok': False, 'error': 'Authentication required'}), 401
    return redirect(url_for('login', next=request.path))


@login_manager.user_loader
def load_user(user_id):
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        return None
    with get_db() as conn:
        return User.get_by_id(conn, uid)


@login_manager.request_loader
def load_user_from_bearer_token(req):
    """Authenticate native/API clients via Authorization: Bearer <token>."""
    auth = req.headers.get('Authorization', '')
    if not auth.startswith('Bearer '):
        return None
    raw = auth[7:].strip()
    if not raw:
        return None
    with get_db() as conn:
        row = get_token_row_by_raw(conn, raw)
        if not row:
            return None
        user = User.get_by_id(conn, row['user_id'])
        if not user or not user.is_active:
            return None
        touch_token_use(conn, row['id'], row['last_used_at'])
        g.api_token_id = row['id']
        return user


@app.errorhandler(404)
def _handle_not_found(err):
    if _is_api_path():
        return _api_error('Not found', 404, 'not_found')
    g.pb_error_page = True   # E10 review fix 7: an error page never reads the pending lists
    return render_template('errors/404.html'), 404


@app.errorhandler(405)
def _handle_method_not_allowed(err):
    if _is_api_path():
        return _api_error('Method not allowed', 405, 'method_not_allowed')
    return 'Method Not Allowed', 405


@app.errorhandler(500)
def _handle_server_error(err):
    app.logger.exception('Unhandled server error')
    if _is_api_path():
        return _api_error('Internal server error', 500, 'server_error')
    g.pb_error_page = True
    return render_template('errors/500.html'), 500


def _save_qt(data):
    qt_id = session.get('qt_id', str(uuid.uuid4()))
    session['qt_id'] = qt_id
    session.modified = True
    with get_db() as conn:
        save_quicktest_session(conn, qt_id, data)
    return qt_id


def _load_qt():
    qt_id = session.get('qt_id')
    if not qt_id:
        return None
    with get_db() as conn:
        return load_quicktest_session(conn, qt_id)


def _without_answer_records(data):
    """A copy of a quiz session's data with the problems' answer records removed (they are never stored)."""
    if isinstance(data, dict) and isinstance(data.get('problems'), list):
        data = dict(data)
        data['problems'] = public_problems(data['problems'], keep_notes=True)
    return data


def _save_lq(data):
    lq_id = session.get('lq_id', str(uuid.uuid4()))
    session['lq_id'] = lq_id
    session.modified = True
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO quicktest_sessions (session_id, data) VALUES (?, ?)",
            (f"lq_{lq_id}", json.dumps(_without_answer_records(data))),
        )
        conn.commit()
    return lq_id


def _load_lq():
    lq_id = session.get('lq_id')
    if not lq_id:
        return None
    with get_db() as conn:
        row = conn.execute(
            "SELECT data FROM quicktest_sessions WHERE session_id = ?",
            (f"lq_{lq_id}",),
        ).fetchone()
        if row:
            return json.loads(row['data'])
    return None


def _option_letter(opt):
    if not opt:
        return ''
    return str(opt).strip()[:1].upper()


def _quiz_explanation(problem):
    return problem.get('explanation') or problem.get('solution') or problem.get('hint') or ''


def _quiz_assist_item(problem, user_answer, question_number):
    correct = problem.get('correct_answer', '')
    user = (user_answer or '').strip().upper()[:1]
    return {
        'question': problem.get('question', ''),
        'options': problem.get('options') or [],
        'correctAnswer': correct,
        'userAnswer': user,
        'modelExplanation': _quiz_explanation(problem),
        'questionNumber': question_number,
        'wasCorrect': bool(user and user == correct),
    }


def _lesson_quiz_session_can_retry(level, subject, topic):
    data = _load_lq()
    if not data:
        return False
    if data.get('level') != level or data.get('subject') != subject or data.get('topic') != topic:
        return False
    return bool(data.get('answers'))


def _render_quiz_results(
    problems,
    score,
    total,
    topic_name,
    lesson_url,
    level,
    subject,
    topic,
    *,
    attempt_date=None,
    back_url=None,
    back_label=None,
    show_wrong_explanations_only=True,
    quiz_attempt_id=None,
    can_retry_wrong=None,
    quiz_xp=0,
    earned=None,
):
    if can_retry_wrong is None:
        can_retry_wrong = _lesson_quiz_session_can_retry(level, subject, topic)
    accuracy_trend = []
    if current_user.is_authenticated:
        with get_db() as conn:
            accuracy_trend = recent_accuracy_trend(conn, current_user.id, limit=10)
    return render_template(
        'lesson_mcq_results.html',
        problems=problems,
        score=score,
        total=total,
        topic_name=topic_name,
        lesson_url=lesson_url,
        level=level,
        subject=subject,
        topic=topic,
        option_letter=_option_letter,
        quiz_explanation=_quiz_explanation,
        quiz_assist_item=_quiz_assist_item,
        attempt_date=attempt_date,
        back_url=back_url or lesson_url,
        back_label=back_label or '← Back to lesson',
        show_wrong_explanations_only=show_wrong_explanations_only,
        quiz_attempt_id=quiz_attempt_id,
        can_retry_wrong=can_retry_wrong,
        accuracy_trend=accuracy_trend,
        quiz_xp=quiz_xp,
        earned=earned,
    )


def _lesson_quiz_available(level, subject, topic):
    try:
        topic_config = TOPICS[level][subject][topic]
    except KeyError:
        return False
    return topic_supports_lesson_quiz(topic_config)

## Problems functionality:

def lesson_problem(fn):
    q, s, hint, marks = fn()
    return {"question": q, "solution": s}

def get_topic_content(level, subject, topic):
    return TOPIC_CONTENT.get((level, subject, topic))

def _selection_key(level, subject, topic, mode, difficulty):
    return f"{level}|{subject}|{topic}|{mode}|{difficulty}"


def _clear_problem_queue(user_id=None, queue_key=None):
    for key in (
        'problem_queue_key',
        'problem_queue',
        'problem_index',
        'problem_variant_name',
    ):
        session.pop(key, None)
    if user_id:
        with get_db() as conn:
            clear_db_problem_queue(conn, user_id, queue_key)


def _build_problem_queue(topic_config, level, subject, topic, mode, difficulty):
    variants_builder = topic_config.get('variants_func')
    if not variants_builder:
        return None

    queue = variants_builder(difficulty, normalize_mode(mode))
    if not queue:
        return None

    return [variant.__name__ for variant in queue]


def _load_queue_state(user_id, queue_key):
    """Return (queue, index, variant_name) from DB or session."""
    if user_id:
        with get_db() as conn:
            stored = get_db_problem_queue(conn, user_id, queue_key)
        if stored and stored.get('queue'):
            return stored['queue'], stored['index'], stored.get('variant_name')
        return None, -1, None
    if session.get('problem_queue_key') != queue_key:
        return None, -1, None
    return (
        session.get('problem_queue'),
        session.get('problem_index', -1),
        session.get('problem_variant_name'),
    )


def _persist_queue_state(user_id, queue_key, queue, index, variant_name):
    if user_id:
        with get_db() as conn:
            save_db_problem_queue(conn, user_id, queue_key, queue, index, variant_name)
    session['problem_queue_key'] = queue_key
    session['problem_queue'] = queue
    session['problem_index'] = index
    session['problem_variant_name'] = variant_name
    session.modified = True


def _get_problem_from_queue(
    topic_config, level, subject, topic, mode, difficulty, action, user_id=None
):
    """Advance or start the variant queue. Returns problem dict."""
    problem, _meta = _generate_queued_problem(
        topic_config, level, subject, topic, mode, difficulty, action, user_id=user_id
    )
    return problem


def _generate_queued_problem(
    topic_config, level, subject, topic, mode, difficulty, action, user_id=None
):
    """
    Generate a problem from the variant queue.

    action:
      - start: rebuild queue and return first item (API) OR start if empty (web)
      - next: advance to next variant
    Returns (problem_dict, meta_dict).
    """
    generator = topic_config['func']
    queue_key = _selection_key(level, subject, topic, mode, difficulty)
    queue, idx, _variant = _load_queue_state(user_id, queue_key)

    rebuild = False
    if action == 'start':
        if user_id is not None:
            rebuild = True
        else:
            rebuild = not queue
    elif not queue:
        rebuild = True

    if rebuild:
        queue = _build_problem_queue(topic_config, level, subject, topic, mode, difficulty)
        if not queue:
            problem = generator(difficulty, mode)
            return problem, {
                'variant_name': None,
                'queue_position': 0,
                'queue_length': 0,
                'can_reroll': False,
            }
        idx = 0
    else:
        idx += 1
        if idx >= len(queue):
            queue = _build_problem_queue(topic_config, level, subject, topic, mode, difficulty)
            if not queue:
                problem = generator(difficulty, mode)
                return problem, {
                    'variant_name': None,
                    'queue_position': 0,
                    'queue_length': 0,
                    'can_reroll': False,
                }
            idx = 0

    variant_name = queue[idx]
    try:
        problem = generator(difficulty, mode, variant_name=variant_name)
    except ValueError as exc:
        # Stale queue entries after variant renames/removals — rebuild once.
        if 'Unknown variant' not in str(exc):
            raise
        queue = _build_problem_queue(topic_config, level, subject, topic, mode, difficulty)
        if not queue:
            problem = generator(difficulty, mode)
            _persist_queue_state(user_id, queue_key, [], 0, None)
            return problem, {
                'variant_name': None,
                'queue_position': 0,
                'queue_length': 0,
                'can_reroll': False,
            }
        idx = 0
        variant_name = queue[idx]
        problem = generator(difficulty, mode, variant_name=variant_name)
    _persist_queue_state(user_id, queue_key, queue, idx, variant_name)
    meta = {
        'variant_name': variant_name,
        'queue_position': idx + 1,
        'queue_length': len(queue),
        'can_reroll': _can_reroll_variant(topic_config, mode, difficulty, variant_name),
    }
    return problem, meta


def _reroll_variant_problem(topic_config, mode, difficulty, variant_name):
    """Regenerate a named variant with fresh random values."""
    if not variant_name or not topic_config.get('variants_func'):
        return None
    generator = topic_config['func']
    return generator(difficulty, mode, variant_name=variant_name)


def _can_reroll_variant(topic_config, mode, difficulty, variant_name):
    if not variant_name or not topic_config.get('variants_func'):
        return False
    variant_fn = resolve_variant_callable(
        topic_config['variants_func'],
        difficulty,
        mode,
        variant_name,
    )
    return variant_is_randomizable(variant_fn)


def _reroll_current_problem(topic_config, level, subject, topic, mode, difficulty, user_id=None):
    """Regenerate the current queue variant without advancing the queue index."""
    queue_key = _selection_key(level, subject, topic, mode, difficulty)
    _queue, _idx, variant_name = _load_queue_state(user_id, queue_key)
    if not variant_name or not topic_config.get('variants_func'):
        return None
    try:
        return _reroll_variant_problem(topic_config, mode, difficulty, variant_name)
    except ValueError as exc:
        # a stale queue entry (a renamed variant, or a European School maths course switch): the caller says so
        if 'Unknown variant' not in str(exc):
            raise
        return None


def _can_reroll_current_variant(topic_config, level, subject, topic, mode, difficulty, user_id=None):
    queue_key = _selection_key(level, subject, topic, mode, difficulty)
    _queue, _idx, variant_name = _load_queue_state(user_id, queue_key)
    if not variant_name or not topic_config.get('variants_func'):
        return False
    return _can_reroll_variant(topic_config, mode, difficulty, variant_name)


_TOPIC_ALIASES = {
    ('gcse', 'cs', 'binary'): 'data_rep',
}


def _resolve_topic_slug(level, subject, topic):
    return _TOPIC_ALIASES.get((level, subject, topic), topic)


## ROUTES

# Live Practice catalogue. A-Level / Physics / MYP stay in TOPICS for later.
GENERATOR_LAUNCH_PATHS = frozenset({
    ('gcse', 'maths'),
    ('gcse', 'cs'),
    ('eursc', 'science'),
    ('eursc', 'maths'),
})


def _launch_paths():
    """GENERATOR_LAUNCH_PATHS, plus European School S6-S7 maths once one of its lessons is registered
    (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 14)."""
    if 'maths67' in (TOPICS.get('eursc') or {}):
        return GENERATOR_LAUNCH_PATHS | {('eursc', 'maths67')}
    return GENERATOR_LAUNCH_PATHS


# --- European School maths: the pupil's course (docs/EURSC_MATHS_S4_S5_PLAN.md, section 6 and decision M3) ---
def _request_maths_course():
    """The course the pupil chose, or None; read once per request. A signed-in pupil's settings decide (the session
    copy is only a cache of them, so a shared browser cannot hand one pupil's course to the next); a visitor's choice
    lives in the session and is moved to the account at login (``_maths_course_on_login``)."""
    if not has_request_context():
        return None
    if 'eursc_maths_course' in g:
        return g.eursc_maths_course
    if current_user.is_authenticated:
        try:
            with get_db() as conn:
                value = get_maths_course(conn, current_user.id)
        except Exception:  # noqa: BLE001 - no course is a valid state (6P is shown)
            value = None
        if value:
            session['eursc_maths_course'] = value
        else:
            session.pop('eursc_maths_course', None)
    else:
        value = eursc_maths_course.normalize(session.get('eursc_maths_course'))
    g.eursc_maths_course = value
    return value


eursc_maths_course.set_resolver(_request_maths_course)


def _maths_course_view(next_url=None):
    """What a page needs to show the course question (M3) or the course switch."""
    chosen = eursc_maths_course.chosen_course()
    current = chosen or eursc_maths_course.DEFAULT_COURSE
    return {
        'chosen': chosen,
        'current': current,
        'label': eursc_maths_course.LABELS[current],
        'next': next_url or (request.full_path.rstrip('?') if has_request_context() else '/'),
        'action': '/eursc/maths/course',
        'default_note': 'Until you choose, you see the 6-period course.',
        'options': [
            {'id': c, 'short': eursc_maths_course.SHORT[c], 'label': eursc_maths_course.LABELS[c],
             'blurb': eursc_maths_course.BLURBS[c], 'active': c == current}
            for c in eursc_maths_course.COURSES
        ],
    }


def _is_eursc_maths(level, subject):
    return level == 'eursc' and subject == 'maths'


# --- European School maths S6-S7: the pupil's course (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 7) ---
def _request_maths67_course():
    """The S6/S7 course (3p or 5p) the pupil chose, or None; read once per request, as for S4/S5: a signed-in pupil's
    settings decide, a visitor's choice lives in the session and is moved to the account at login. It only decides
    which course's lessons the Learn page shows (each lesson belongs to one course)."""
    if not has_request_context():
        return None
    if 'eursc_maths67_course' in g:
        return g.eursc_maths67_course
    if current_user.is_authenticated:
        try:
            with get_db() as conn:
                value = get_maths67_course(conn, current_user.id)
        except Exception:  # noqa: BLE001 - no course is a valid state (5P is shown)
            value = None
    else:
        value = eursc_maths67.normalize(session.get('eursc_maths67_course'))
    g.eursc_maths67_course = value
    return value


def _maths67_course_view(next_url=None):
    """The S6/S7 course question or switch, in the shape of ``_maths_course_view`` (partials/maths_course.html)."""
    chosen = _request_maths67_course()
    current = chosen or eursc_maths67.DEFAULT_COURSE
    return {
        'chosen': chosen,
        'current': current,
        'label': eursc_maths67.LABELS[current],
        'next': next_url or (request.full_path.rstrip('?') if has_request_context() else '/'),
        'action': '/eursc/maths67/course',
        'default_note': 'Until you choose, you see the 5-period course.',
        'options': [
            {'id': c, 'short': eursc_maths67.SHORT[c], 'label': eursc_maths67.LABELS[c],
             'blurb': eursc_maths67.BLURBS[c], 'active': c == current}
            for c in eursc_maths67.COURSES
        ],
    }


def _is_eursc_maths67(level, subject):
    return level == 'eursc' and subject == 'maths67'
GENERATOR_DEFAULT_LEVEL = 'eursc'
GENERATOR_DEFAULT_SUBJECT = 'science'
GENERATOR_DEFAULT_TOPIC = 'what_is_science'
GENERATOR_DEFAULT_MODE = 'standard'
GENERATOR_DEFAULT_DIFFICULTY = 'foundational'
_GENERATOR_PICKER_KEYS = ('level', 'subject', 'topic', 'mode', 'difficulty')


def _generator_path_allowed(level, subject):
    return (level, subject) in _launch_paths()


def _normalize_generator_mode(level, subject, topic, mode, difficulty=None):
    """Normalize a mode and safely clamp it to the topic's capabilities.

    Pass ``difficulty`` at generate time so an advertised advanced mode that
    is empty at this tier (for example ``what_is_science`` foundational
    ``multi_step``) clamps to standard instead of 500ing.
    """
    mode = normalize_mode(mode)
    supported = topic_mode_capabilities(level, subject, topic)
    if mode not in supported:
        return 'standard'
    if (
        difficulty in ('foundational', 'intermediate', 'difficult')
        and mode in ADVANCED_MODES
    ):
        try:
            vf = TOPICS[level][subject][topic].get('variants_func')
        except KeyError:
            return mode
        if callable(vf):
            try:
                if not vf(difficulty, mode):
                    return 'standard'
            except (TypeError, ValueError):
                return 'standard'
    return mode


def _generator_launch_restricted():
    live = {(lv, sub) for lv, subjects in TOPICS.items() for sub in subjects}
    return frozenset(live) != _launch_paths()


def _generator_launch_level_ids():
    allowed = {lv for lv, _sub in _launch_paths()}
    return [lv for lv in ('gcse', 'alevel', 'myp', 'eursc') if lv in allowed]


def _launch_default_topic(level, subject):
    topics = (TOPICS.get(level) or {}).get(subject) or {}
    for slug, _cfg in iter_topics(topics):
        if slug != 'es0_fixture':
            return slug
    return GENERATOR_DEFAULT_TOPIC


def _normalize_generator_scope(level, subject, topic):
    """Clamp generator selections to GENERATOR_LAUNCH_PATHS."""
    if not _generator_path_allowed(level, subject):
        return GENERATOR_DEFAULT_LEVEL, GENERATOR_DEFAULT_SUBJECT, GENERATOR_DEFAULT_TOPIC
    try:
        TOPICS[level][subject][topic]
    except KeyError:
        topic = _launch_default_topic(level, subject)
    return level, subject, topic


_GENERATOR_DIFFICULTIES = frozenset({'foundational', 'intermediate', 'difficult'})


def _problem_is_gradable(problem):
    if not problem:
        return False
    if problem.get('options') and problem.get('correct_answer'):
        return True
    if problem.get('correct_answer_raw') is not None:
        return True
    if problem.get('correct_answer'):
        return True
    return False


def _freeze_problem_payload(problem):
    payload = _problem_client_payload(problem)
    # Server-side checker data (the required written form, which proof steps may swap) that practice grades
    # with but the client payload never carries. Kept in the frozen copy so set work is graded the same way;
    # models.class_assignments.strip_problem_keys removes it again on every way out, answered or not.
    for key in SERVER_ONLY_KEYS:
        if key not in NOT_FROZEN_KEYS and problem.get(key):
            payload[key] = problem[key]
    if not payload.get('question'):
        payload['question'] = problem.get('question') or ''
    return json.loads(json.dumps(payload, default=str))


def _live_catalogue_topics():
    out = []
    for level, subject in sorted(_launch_paths()):
        topics = (TOPICS.get(level) or {}).get(subject) or {}
        for slug, cfg in iter_topics(topics):
            if slug == 'es0_fixture' or not cfg.get('func'):
                continue
            if _is_eursc_maths(level, subject):
                # the teacher picks the course with the topic (docs/EURSC_MATHS_S4_S5_PLAN.md, section 6)
                for course in cfg.get('courses', ()):
                    with eursc_maths_course.course(course):
                        modes = topic_mode_capabilities(level, subject, slug)
                    out.append({
                        'level': level,
                        'subject': subject,
                        'topic': slug,
                        'course': course,
                        'label': f"{cfg.get('name', slug)} ({eursc_maths_course.SHORT[course]})",
                        'modes': modes,
                    })
                continue
            label = cfg.get('name', slug.replace('_', ' ').title())
            if _is_eursc_maths67(level, subject):
                course = cfg['courses'][0]
                label = f"{label} ({YEAR_LABELS.get(cfg['placement'][course])} {eursc_maths67.SHORT[course]})"
            out.append({
                'level': level,
                'subject': subject,
                'topic': slug,
                'label': label,
                'modes': topic_mode_capabilities(level, subject, slug),
            })
    return out


def _freeze_class_work_problems(level, subject, topic, mode, difficulty, count, rng=None, course=None):
    if _is_eursc_maths(level, subject):
        # European School maths: the frozen questions are the chosen course's (an unknown course is refused)
        try:
            courses = TOPICS[level][subject][topic].get('courses', ())
        except KeyError:
            raise ValueError('invalid_topic')
        chosen = eursc_maths_course.normalize(course) or (courses[0] if len(courses) == 1 else None)
        if chosen not in courses:
            raise ValueError('invalid_topic')
        with eursc_maths_course.course(chosen):
            return _freeze_class_work_draw(level, subject, topic, mode, difficulty, count, rng=rng)
    return _freeze_class_work_draw(level, subject, topic, mode, difficulty, count, rng=rng)


def _freeze_class_work_draw(level, subject, topic, mode, difficulty, count, rng=None):
    if not _generator_path_allowed(level, subject):
        raise ValueError('invalid_topic')
    try:
        topic_config = TOPICS[level][subject][topic]
    except KeyError:
        raise ValueError('invalid_topic')
    if not topic_config.get('func'):
        raise ValueError('invalid_topic')
    if difficulty not in _GENERATOR_DIFFICULTIES:
        raise ValueError('invalid_difficulty')
    try:
        count = int(count)
    except (TypeError, ValueError):
        raise ValueError('invalid_count')
    if count < MIN_ASSIGNMENT_QUESTIONS or count > MAX_ASSIGNMENT_QUESTIONS:
        raise ValueError('invalid_count')
    mode = _normalize_generator_mode(
        level, subject, topic, mode, difficulty=difficulty
    )
    generator = topic_config['func']
    if uses_whole_pool(level, subject):
        # GCSE maths: every slot of the tier pool once before any kind comes round again (decision V8); the frozen
        # copy is stored whole, as before, so nothing about the draw is kept.
        try:
            drawn = generate_from_pool(generator, topic_config.get('variants_func'), difficulty, mode, count,
                                       rng=rng, accept=_problem_is_gradable, kind_check=(mode == 'mcq'))
        except ValueError:
            raise ValueError('generate_failed')
        return [_freeze_problem_payload(problem) for problem, _name in drawn], mode
    queue = _build_problem_queue(topic_config, level, subject, topic, mode, difficulty) or []
    problems = []
    for i in range(count):
        problem = None
        for attempt in range(3):
            try:
                if queue:
                    variant = queue[(i + attempt) % len(queue)]
                    try:
                        problem = generator(difficulty, mode, variant_name=variant)
                    except TypeError:
                        problem = generator(difficulty, mode)
                else:
                    problem = generator(difficulty, mode)
            except (TypeError, ValueError):
                try:
                    problem = generator(difficulty, mode)
                except (TypeError, ValueError):
                    problem = None
            if _problem_is_gradable(problem):
                break
        if not _problem_is_gradable(problem):
            raise ValueError('generate_failed')
        problems.append(_freeze_problem_payload(problem))
    return problems, mode


def _parse_assignment_scope(payload):
    level = (payload.get('level') or '').strip()
    subject = (payload.get('subject') or '').strip()
    topic = (payload.get('topic') or '').strip()
    difficulty = (payload.get('difficulty') or '').strip() or GENERATOR_DEFAULT_DIFFICULTY
    mode = payload.get('mode') or GENERATOR_DEFAULT_MODE
    count = payload.get('count')
    return level, subject, topic, difficulty, mode, count


def _remember_generator_selection(level, subject, topic, mode, difficulty):
    session['generator_selection'] = {
        'level': level,
        'subject': subject,
        'topic': topic,
        'mode': mode,
        'difficulty': difficulty,
    }
    session.modified = True


def _selection_tuple_from_mapping(data):
    if not isinstance(data, dict):
        return None
    level = data.get('level') or GENERATOR_DEFAULT_LEVEL
    subject = data.get('subject') or GENERATOR_DEFAULT_SUBJECT
    topic = _resolve_topic_slug(
        level, subject, data.get('topic') or GENERATOR_DEFAULT_TOPIC,
    )
    level, subject, topic = _normalize_generator_scope(level, subject, topic)
    difficulty = data.get('difficulty') or GENERATOR_DEFAULT_DIFFICULTY
    if difficulty not in _GENERATOR_DIFFICULTIES:
        difficulty = GENERATOR_DEFAULT_DIFFICULTY
    mode = _normalize_generator_mode(
        level, subject, topic, data.get('mode') or GENERATOR_DEFAULT_MODE
    )
    return level, subject, topic, mode, difficulty


def _restored_generator_selection():
    stored = _selection_tuple_from_mapping(session.get('generator_selection'))
    if stored:
        return stored
    if current_user.is_authenticated:
        with get_db() as conn:
            items = list_recent_practised_topics(conn, current_user.id, limit=16)
        for item in items:
            if not item.get('difficulty'):
                continue
            if not _generator_path_allowed(item.get('level') or '', item.get('subject') or ''):
                continue
            restored = _selection_tuple_from_mapping(item)
            if restored:
                return restored
    return (
        GENERATOR_DEFAULT_LEVEL,
        GENERATOR_DEFAULT_SUBJECT,
        GENERATOR_DEFAULT_TOPIC,
        GENERATOR_DEFAULT_MODE,
        GENERATOR_DEFAULT_DIFFICULTY,
    )


def _picker_values_from(values, fallback):
    level, subject, topic, mode, difficulty = fallback
    if values.get('level'):
        level = values.get('level')
    if values.get('subject'):
        subject = values.get('subject')
    if values.get('topic'):
        topic = values.get('topic')
    if values.get('mode'):
        mode = values.get('mode')
    if values.get('difficulty'):
        difficulty = values.get('difficulty')
    topic = _resolve_topic_slug(level, subject, topic)
    level, subject, topic = _normalize_generator_scope(level, subject, topic)
    if difficulty not in _GENERATOR_DIFFICULTIES:
        difficulty = GENERATOR_DEFAULT_DIFFICULTY
    mode = _normalize_generator_mode(level, subject, topic, mode)
    return level, subject, topic, mode, difficulty


def _recent_topics_for_generator(conn, user_id, *, selected_diff='foundational'):
    """Topic chips for the home strip, clamped to the live generator catalogue."""
    fallback_diff = selected_diff if selected_diff in _GENERATOR_DIFFICULTIES else 'foundational'
    items = list_recent_practised_topics(conn, user_id, limit=16)
    out = []
    seen = set()
    for item in items:
        level = item.get('level') or ''
        subject = item.get('subject') or ''
        topic = _resolve_topic_slug(level, subject, item.get('topic') or '')
        if not _generator_path_allowed(level, subject):
            continue
        try:
            cfg = TOPICS[level][subject][topic]
        except KeyError:
            continue
        key = (level, subject, topic)
        if key in seen:
            continue
        seen.add(key)
        difficulty = item.get('difficulty') or fallback_diff
        if difficulty not in _GENERATOR_DIFFICULTIES:
            difficulty = fallback_diff
        out.append({
            'level': level,
            'subject': subject,
            'topic': topic,
            'label': item.get('topic_label') or cfg.get('name') or topic.replace('_', ' ').title(),
            'difficulty': difficulty,
        })
        if len(out) >= 8:
            break
    return out


# --- E7 Phase 3: mobile welcome flow (docs/MASCOT_MOTION_AND_ONBOARDING.md §3.4) ---
# Real tracks only (David's decision #1): EURSC + GCSE, no A-level/G8/MYP — which
# LEVELS are welcome-eligible is a deliberate, hardcoded product decision (a new
# level needs its own icon/label/copy review before it belongs in onboarding).
# Which SUBJECTS appear under an eligible level is *not* hardcoded: it's the live
# intersection with GENERATOR_LAUNCH_PATHS, via _welcome_level_subjects() below, so
# a newly-launched subject under an already-eligible level (e.g. a future GCSE
# Physics) is offered automatically with no parallel hand-edit needed here.
_WELCOME_LEVEL_ORDER = ('eursc', 'gcse')
# Preferred display order for known subjects within a level. A launch path whose
# subject isn't listed here still appears (sorted alphabetically, after the
# preferred ones) rather than being silently dropped.
_WELCOME_SUBJECT_DISPLAY_ORDER = {'eursc': ('science', 'maths'), 'gcse': ('maths', 'cs')}
WELCOME_SURPRISE = 'surprise'
# Safety invariant relied on by welcome_step(): no real registry topic slug may ever
# equal WELCOME_SURPRISE, or the "surprise me" card would collide with a real topic.
assert not any(
    slug == WELCOME_SURPRISE
    for subjects in TOPICS.values()
    for topics in subjects.values()
    for slug in topics
), 'a registry topic slug collides with WELCOME_SURPRISE'


def _welcome_level_subjects(level):
    """Live subjects for a welcome-eligible level: the actual GENERATOR_LAUNCH_PATHS
    entries under this level, preferred ones first, any others appended (sorted) —
    so a newly-launched subject is never silently missing from /welcome."""
    live = {subject for lvl, subject in _launch_paths() if lvl == level}
    preferred = [s for s in _WELCOME_SUBJECT_DISPLAY_ORDER.get(level, ()) if s in live]
    extra = sorted(live - set(preferred))
    return preferred + extra


def _welcome_tracks():
    """Real, live tracks for the welcome level picker (never A-level/MYP/G8)."""
    tracks = []
    for level in _WELCOME_LEVEL_ORDER:
        for subject in _welcome_level_subjects(level):
            topics = (TOPICS.get(level) or {}).get(subject) or {}
            if _is_eursc_maths(level, subject) or _is_eursc_maths67(level, subject):
                # one track per (year, course): eursc_maths_s4_6p, eursc_maths67_s6_3p (the science keys eursc_s1 ... stay)
                labels = eursc_maths67.LABELS if _is_eursc_maths67(level, subject) else eursc_maths_course.LABELS
                pairs = sorted({(cfg['placement'][c], c) for cfg in topics.values() for c in cfg.get('courses', ())})
                for year, course in pairs:
                    tracks.append({
                        'key': f'{level}_{subject}_{year}_{course}',
                        'label': (f"{LEVEL_LABELS.get(level, level.title())} {YEAR_LABELS.get(year, year.upper())} "
                                  f"{SUBJECT_LABELS.get(subject, subject.title())} ({labels[course]})"),
                        'level': level,
                        'subject': subject,
                        'year': year,
                        'course': course,
                        'icon': subject,
                    })
                continue
            years = sorted({
                cfg.get('year') for _slug, cfg in topics.items() if cfg.get('year')
            })
            if years:
                for year in years:
                    tracks.append({
                        'key': f'{level}_{year}',
                        'label': f"{LEVEL_LABELS.get(level, level.title())} {YEAR_LABELS.get(year, year.upper())}",
                        'level': level,
                        'subject': subject,
                        'year': year,
                        'icon': subject,
                    })
            else:
                tracks.append({
                    'key': f'{level}_{subject}',
                    'label': f"{LEVEL_LABELS.get(level, level.title())} {SUBJECT_LABELS.get(subject, subject.title())}",
                    'level': level,
                    'subject': subject,
                    'year': None,
                    'icon': subject,
                })
    return tracks


def _welcome_track(key):
    if not key:
        return None
    for track in _welcome_tracks():
        if track['key'] == key:
            return track
    return None


def _welcome_science_blurbs():
    """slug -> one-line blurb, EURSC science only (SYLLABUS_MODULES objectives[0])."""
    return {
        meta['slug']: meta['objectives'][0]
        for meta in SYLLABUS_MODULES.values()
        if meta.get('slug') and meta.get('objectives')
    }


def _welcome_topics(track):
    """Real topics for a track (excludes the PB_TESTING-only fixture topic)."""
    if not track:
        return []
    topics = (TOPICS.get(track['level']) or {}).get(track['subject']) or {}
    blurbs = _welcome_science_blurbs() if track['subject'] == 'science' else {}
    out = []
    for slug, cfg in iter_topics(topics):
        if slug == 'es0_fixture':
            continue
        if track.get('course'):
            if (cfg.get('placement') or {}).get(track['course']) != track.get('year'):
                continue
        elif track.get('year') and cfg.get('year') != track['year']:
            continue
        out.append({
            'slug': slug,
            'name': cfg.get('name') or slug.replace('_', ' ').title(),
            'blurb': blurbs.get(slug),
        })
    return out


def _welcome_topic_slugs(track):
    return {t['slug'] for t in _welcome_topics(track)}


@app.get('/welcome')
@login_required
def welcome():
    step = request.args.get('step', 'hello')
    if step not in ('hello', 'level', 'topic', 'ready'):
        step = 'hello'

    with get_db() as conn:
        settings = get_profile_settings(conn, current_user.id)
    welcome_info = settings['welcome']

    track = _welcome_track(welcome_info['level'])
    topic_slugs = _welcome_topic_slugs(track) if track else set()
    chosen_topic = welcome_info['topic'] if welcome_info['topic'] in topic_slugs else None

    if welcome_info['done']:
        if step == 'ready' and track and chosen_topic:
            pass  # harmless to show their own Start card again
        else:
            return redirect(url_for('index'))
    else:
        if step == 'topic' and not track:
            return redirect(url_for('welcome', step='level'))
        if step == 'ready' and not chosen_topic:
            if not track:
                return redirect(url_for('welcome', step='level'))
            return redirect(url_for('welcome', step='topic'))

    all_topics = _welcome_topics(track) if track else []
    topics = all_topics[:7]
    chosen_topic_label = next(
        (t['name'] for t in all_topics if t['slug'] == chosen_topic),
        chosen_topic,
    )

    return render_template(
        'welcome.html',
        step=step,
        tracks=_welcome_tracks(),
        track=track,
        topics=topics,
        chosen_topic=chosen_topic,
        chosen_topic_label=chosen_topic_label,
        welcome_surprise=WELCOME_SURPRISE,
        hide_study_buddy=True,
    )


@app.post('/welcome/step')
@login_required
def welcome_step():
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('welcome', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('welcome'))

    step = request.form.get('step')

    # E10 (docs/ZORP_ARRIVAL_AND_CELEBRATIONS_PLAN.md A1): the arrival film on /welcome tells the origin story, so every
    # accepted step (Let's go, a level, a topic, Skip for now) records it as seen or skipped (set_guide_origin), and the
    # old origin story never plays after it. A refused step (bad CSRF, a level or topic not on offer) writes nothing.
    if step == 'skip':
        with get_db() as conn:
            set_welcome_state(conn, current_user.id, done=True)
            set_guide_origin(conn, current_user.id, True)
        return redirect(url_for('index'))

    if step == 'hello':
        with get_db() as conn:
            set_guide_origin(conn, current_user.id, True)
        return redirect(url_for('welcome', step='level'))

    if step == 'level':
        level_key = request.form.get('level')
        track = _welcome_track(level_key)
        if not track:
            flash_for('welcome', "Pick one of the tracks below.", 'error')
            return redirect(url_for('welcome', step='level'))
        with get_db() as conn:
            settings = get_profile_settings(conn, current_user.id)
            existing_topic = settings['welcome']['topic']
            new_topic = existing_topic if existing_topic in _welcome_topic_slugs(track) else None
            set_welcome_state(conn, current_user.id, level=track['key'], topic=new_topic)
            set_guide_origin(conn, current_user.id, True)
            if track.get('course') and track['subject'] == 'maths67':
                set_maths67_course(conn, current_user.id, track['course'])
                session['eursc_maths67_course'] = track['course']
            elif track.get('course'):
                set_maths_course(conn, current_user.id, track['course'])
                session['eursc_maths_course'] = track['course']
        return redirect(url_for('welcome', step='topic'))

    if step == 'topic':
        with get_db() as conn:
            settings = get_profile_settings(conn, current_user.id)
        track = _welcome_track(settings['welcome']['level'])
        if not track:
            return redirect(url_for('welcome', step='level'))
        topic_slugs = _welcome_topic_slugs(track)
        posted_topic = request.form.get('topic')
        if posted_topic == WELCOME_SURPRISE:
            choices = sorted(topic_slugs)
            if not choices:
                flash_for('welcome', 'No topics available for that track yet.', 'error')
                return redirect(url_for('welcome', step='topic'))
            chosen = random.choice(choices)
        elif posted_topic in topic_slugs:
            chosen = posted_topic
        else:
            flash_for('welcome', 'Pick one of the topics below.', 'error')
            return redirect(url_for('welcome', step='topic'))
        with get_db() as conn:
            set_welcome_state(conn, current_user.id, topic=chosen, done=True)
            set_guide_origin(conn, current_user.id, True)
        return redirect(url_for('welcome', step='ready'))

    return redirect(url_for('welcome'))


@app.route('/', methods=['GET', 'POST'])
def index():
    if 'anon_count' not in session:
        session['anon_count'] = 0

    problem = None
    error = None
    limit_hit = False
    ANON_DAILY_LIMIT = 999

    fallback = _restored_generator_selection()
    if request.method == 'POST':
        selected_level, selected_subject, selected_topic, selected_mode, selected_diff = (
            _picker_values_from(request.form, fallback)
        )
        selected_mode = _normalize_generator_mode(
            selected_level,
            selected_subject,
            selected_topic,
            selected_mode,
            difficulty=selected_diff,
        )
        action = request.form.get('action', 'start')
    elif any(request.args.get(key) for key in _GENERATOR_PICKER_KEYS):
        selected_level, selected_subject, selected_topic, selected_mode, selected_diff = (
            _picker_values_from(request.args, fallback)
        )
        action = 'start'
    else:
        selected_level, selected_subject, selected_topic, selected_mode, selected_diff = fallback
        if not can_access_difficulty(current_user, selected_diff):
            selected_diff = GENERATOR_DEFAULT_DIFFICULTY
        action = 'start'


    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            error = 'Your session expired. Please try again.'
        elif not can_access_difficulty(current_user, selected_diff):
            error = (
                'Difficult questions require a free account. '
                'Sign up or log in to continue.'
            )
        elif (
            not current_user.is_authenticated
            and session['anon_count'] >= ANON_DAILY_LIMIT
        ):
            limit_hit = True
        else:
            try:
                topic_config = TOPICS[selected_level][selected_subject][selected_topic]
                generator = topic_config['func']

                if action == 'reroll':
                    problem = _reroll_current_problem(
                        topic_config,
                        selected_level,
                        selected_subject,
                        selected_topic,
                        selected_mode,
                        selected_diff,
                    )
                    if problem is None:
                        error = 'Could not refresh this question. Generate a new one instead.'
                elif action == 'next' and topic_config.get('variants_func'):
                    problem = _get_problem_from_queue(
                        topic_config,
                        selected_level,
                        selected_subject,
                        selected_topic,
                        selected_mode,
                        selected_diff,
                        action='next'
                    )
                elif topic_config.get('variants_func'):
                    problem = _get_problem_from_queue(
                        topic_config,
                        selected_level,
                        selected_subject,
                        selected_topic,
                        selected_mode,
                        selected_diff,
                        action='start'
                    )
                else:
                    _clear_problem_queue()
                    problem = generator(selected_diff, selected_mode)

                if problem is not None:
                    if not current_user.is_authenticated:
                        session['anon_count'] += 1
                    session['last_problem_payload'] = {
                        'level': selected_level,
                        'subject': selected_subject,
                        'topic': selected_topic,
                        'mode': selected_mode,
                        'difficulty': selected_diff,
                        'variant_name': session.get('problem_variant_name'),
                        'problem': problem,
                    }
                    session.modified = True
                    _remember_generator_selection(
                        selected_level,
                        selected_subject,
                        selected_topic,
                        selected_mode,
                        selected_diff,
                    )
                    _track_question_generated(
                        selected_level,
                        selected_subject,
                        selected_topic,
                        selected_diff,
                    )
            except KeyError:
                _clear_problem_queue()
                error = 'Invalid combination. Please try again.'

    can_reroll_variant = False
    if problem and not error:
        try:
            topic_config = TOPICS[selected_level][selected_subject][selected_topic]
            can_reroll_variant = _can_reroll_current_variant(
                topic_config,
                selected_level,
                selected_subject,
                selected_topic,
                selected_mode,
                selected_diff,
            )
        except KeyError:
            can_reroll_variant = False

    recent_topics = []
    today_card = None
    if current_user.is_authenticated:
        with get_db() as conn:
            recent_topics = _recent_topics_for_generator(
                conn, current_user.id, selected_diff=selected_diff,
            )
            # E11 Phase 4 (plan 4.4): the Today strip (questions right, effort points and the streak, with the week's dots)
            today_card = progress_bits.today(conn, current_user.id)
            today_card['dots'] = streak_week_dots(conn, current_user.id)

    # the generators label a problem with its slug title-cased ("Bidmas"); the link shows the registry's name
    revise_topic_name = _topic_label(selected_level, selected_subject, selected_topic) if problem else None
    return render_template(
        'index.html',
        problem=problem,
        revise_topic_name=revise_topic_name,
        error=error,
        limit_hit=limit_hit,
        selected_level=selected_level,
        selected_subject=selected_subject,
        selected_topic=selected_topic,
        selected_mode=selected_mode,
        selected_diff=selected_diff,
        hide_generator_mode=False,
        queue_active=bool(session.get('problem_queue')),
        can_reroll_variant=can_reroll_variant,
        generator_launch_restricted=_generator_launch_restricted(),
        generator_launch_levels=[
            {'id': lv, 'label': LEVEL_LABELS.get(lv, lv.title())}
            for lv in _generator_launch_level_ids()
        ],
        generator_topics=_generator_topic_options(),
        maths_course=(_maths_course_view(f'/?level=eursc&subject=maths&topic={selected_topic}')
                      if _is_eursc_maths(selected_level, selected_subject) else None),
        recent_topics=recent_topics,
        today_card=today_card,
        # E10 phase 3: only the question that Start on /welcome (the arrival) asks for is coached (guide.js decides if it is due)
        coach_first=bool(problem and not error and request.method == 'POST' and request.form.get('coach') == '1'),
    )



@app.post('/eursc/maths67/course')
def eursc_maths67_course_choose():
    """Remember the S6/S7 maths course (3P or 5P): which course's lessons the Learn page shows."""
    if not _validate_csrf(request.form.get('csrf_token')):
        return redirect(url_for('topics_index'))
    target = _safe_redirect_target(request.form.get('next'), 'topics_index')
    value = eursc_maths67.normalize(request.form.get('course'))
    if value is None:
        abort(400)
    session['eursc_maths67_course'] = value
    g.pop('eursc_maths67_course', None)
    if current_user.is_authenticated:
        with get_db() as conn:
            set_maths67_course(conn, current_user.id, value)
    return redirect(target)


@app.post('/eursc/maths/course')
def eursc_maths_course_choose():
    """Remember the European School maths course (decision M3: asked once, changeable from the same switch)."""
    if not _validate_csrf(request.form.get('csrf_token')):
        return redirect(url_for('topics_index'))
    target = _safe_redirect_target(request.form.get('next'), 'topics_index')
    value = eursc_maths_course.normalize(request.form.get('course'))
    if value is None:
        abort(400)
    session['eursc_maths_course'] = value
    g.pop('eursc_maths_course', None)
    if current_user.is_authenticated:
        with get_db() as conn:
            set_maths_course(conn, current_user.id, value)
    return redirect(target)


@app.route("/topic/<level>/<subject>/<topic>")
def topic_page(level, subject, topic):
    spec = _lesson_render_spec(level, subject, topic)
    if not spec:
        return "Topic not found", 404

    _track_topic_opened(level, subject, topic)
    template_name, context = spec
    return render_template(template_name, **context)


@app.route("/ibl/eursc/science/<slug>")
def eursc_ibl_page(slug):
    page = IBL_PAGES.get(slug)
    if not page:
        return "Not found", 404
    return render_template(page["template"], ibl=page)



LEVEL_LABELS = {
    'gcse': 'GCSE',
    'alevel': 'A-Level',
    'myp': 'IB MYP',
    'eursc': 'European School',
}
YEAR_LABELS = {
    's1': 'S1',
    's2': 'S2',
    's3': 'S3',
    's4': 'S4',
    's5': 'S5',
    's6': 'S6',
    's7': 'S7',
}
SUBJECT_LABELS = {
    'maths': 'Mathematics',
    'maths67': 'Mathematics',
    'physics': 'Physics',
    'cs': 'Computer Science',
    'chemistry': 'Chemistry',
    'science': 'Integrated Science',
}
PROFILE_VISIBILITY_LABELS = {
    'public': 'Public',
    'followers_only': 'Followers only',
    'private': 'Private',
}
SHARE_VISIBILITY_LABELS = PROFILE_VISIBILITY_LABELS


def _topic_label(level, subject, topic):
    try:
        return TOPICS[level][subject][topic].get('name', topic.replace('_', ' ').title())
    except KeyError:
        return topic.replace('_', ' ').title()


def _track_topic_opened(level, subject, topic):
    if not current_user.is_authenticated:
        return
    label = _topic_label(level, subject, topic)
    with get_db() as conn:
        record_topic_opened(conn, current_user.id, level, subject, topic, label)
        record_activity_event(
            conn,
            current_user.id,
            ACTIVITY_TOPIC_OPENED,
            {
                'level': level,
                'subject': subject,
                'topic': topic,
                'topic_label': label,
            },
            VISIBILITY_FOLLOWERS,
        )
    _record_study_activity(current_user.id)


def _track_question_generated(level, subject, topic, difficulty):
    if not current_user.is_authenticated:
        return
    label = _topic_label(level, subject, topic)
    with get_db() as conn:
        record_question_generated(
            conn,
            current_user.id,
            level,
            subject,
            topic,
            label,
            difficulty,
        )
        record_activity_event(
            conn,
            current_user.id,
            ACTIVITY_QUESTION_GENERATED,
            {
                'level': level,
                'subject': subject,
                'topic': topic,
                'topic_label': label,
                'difficulty': difficulty,
            },
            VISIBILITY_FOLLOWERS,
        )
    _record_study_activity(current_user.id)


def _note_recovery(correct, *, hint_sent=False, bigger_seen=False, answer_seen=False):
    """E11 Phase 2 (docs/BADGES_AND_CELEBRATIONS_PLAN.md section 3, the Recovery line). The practice check routes see every try at
    the question on screen (the session problem, `last_problem_payload`, replaced for each new question), so they can tell a right
    answer after a wrong one, and a right answer after the bigger hint of a question the server sent a hint for. Each is one private
    event, once per question (no effort points, never in a feed). Small flags on the session problem: rc.w a wrong try seen, rc.h a
    hint sent, rc.d recorded (or closed). The bigger hint opening is the page's word (`bigger_hint`); it counts only where a hint was
    sent. A check that says the answer was seen (`answer_seen`, Show answer opened) closes the question: no Recovery badge for it."""
    if not current_user.is_authenticated:
        return
    stored = session.get('last_problem_payload')
    if not isinstance(stored, dict) or stored.get('source') == 'quicktest' or stored.get('mode') == 'lesson':
        return
    flags = stored.get('rc') if isinstance(stored.get('rc'), dict) else {}
    before = dict(flags)
    kinds = []
    if answer_seen:
        flags['d'] = 1
    if not correct:
        flags['w'] = 1
        if hint_sent:
            flags['h'] = 1
    elif not flags.get('d') and (flags.get('w') or flags.get('h')):
        if flags.get('w'):
            kinds.append(ACTIVITY_RETRY_CORRECT)
        if flags.get('h') and bigger_seen:
            kinds.append(ACTIVITY_HINT_CORRECT)
        if kinds:
            flags['d'] = 1
    if flags != before:
        stored['rc'] = flags
        session['last_problem_payload'] = stored
        session.modified = True
    if kinds:
        payload = {'level': stored.get('level') or '', 'subject': stored.get('subject') or '', 'topic': stored.get('topic') or ''}
        with get_db() as conn:
            for kind in kinds:
                record_activity_event(conn, current_user.id, kind, payload, VISIBILITY_PRIVATE)
        _record_study_activity(current_user.id)


def _track_mcq_answered(
    level,
    subject,
    topic,
    difficulty,
    user_answer,
    correct_answer,
    correct,
    *,
    attempt_group_id=None,
    part_index=None,
    part_total=None,
    score=None,
    score_total=None,
):
    if not current_user.is_authenticated:
        return None
    label = _topic_label(level, subject, topic)
    with get_db() as conn:
        attempt_id = record_generator_mcq_attempt(
            conn,
            current_user.id,
            level,
            subject,
            topic,
            'mcq',
            difficulty,
            user_answer,
            correct_answer,
            correct,
            attempt_group_id=attempt_group_id,
            part_index=part_index,
            part_total=part_total,
            score=score,
            score_total=score_total,
        )
        record_mcq_answered(
            conn,
            current_user.id,
            level,
            subject,
            topic,
            label,
            correct,
            score=score,
            score_total=score_total,
        )
        activity_payload = {
            'level': level,
            'subject': subject,
            'topic': topic,
            'topic_label': label,
            'difficulty': difficulty,
            'user_answer': user_answer,
            'correct_answer': correct_answer,
            'correct': bool(correct),
        }
        if score_total is not None:
            activity_payload['score'] = score
            activity_payload['score_total'] = score_total
        record_activity_event(
            conn,
            current_user.id,
            ACTIVITY_MCQ_ANSWERED,
            activity_payload,
            VISIBILITY_FOLLOWERS,
        )
    return attempt_id


def _cohort_from_stored_problem(stored, correct, *, field_correct_raw=None):
    """Record an anonymous cohort sample and return public stats if eligible."""
    if not isinstance(stored, dict):
        return None
    problem = stored.get('problem') or {}
    level = (stored.get('level') or '').strip()
    subject = (stored.get('subject') or '').strip()
    topic = (stored.get('topic') or '').strip()
    if not (problem and level and subject and topic):
        return None
    with get_db() as conn:
        return record_and_get_cohort(
            conn,
            problem,
            level=level,
            subject=subject,
            topic=topic,
            variant_name=stored.get('variant_name') or problem.get('variant_name'),
            correct=bool(correct),
            field_correct_raw=field_correct_raw,
        )


def _track_quiz_completed(level, subject, topic, score, total):
    if not current_user.is_authenticated:
        return
    label = _topic_label(level, subject, topic)
    with get_db() as conn:
        settings = get_profile_settings(conn, current_user.id)
        visibility = VISIBILITY_FOLLOWERS
        if settings.get('auto_share_quiz'):
            visibility = _normalize_share_visibility(settings.get('default_share_visibility'))
        record_quiz_completed(
            conn,
            current_user.id,
            level,
            subject,
            topic,
            label,
            score,
            total,
        )
        record_activity_event(
            conn,
            current_user.id,
            ACTIVITY_QUIZ_COMPLETED,
            {
                'level': level,
                'subject': subject,
                'topic': topic,
                'topic_label': label,
                'score': score,
                'total': total,
                'auto_shared': bool(settings.get('auto_share_quiz')),
            },
            visibility,
        )
    _record_study_activity(current_user.id)


def _public_profile_url(handle):
    return url_for('public_profile', handle=handle)


def _build_public_profile_context(target_user, viewer_id=None):
    with get_db() as conn:
        settings = get_profile_settings(conn, target_user.id)
        if not can_view_profile(conn, viewer_id, target_user.id, settings):
            return None
        activity = get_activity_summary(conn, target_user.id)
        followers = follower_count(conn, target_user.id)
        following = following_count(conn, target_user.id)
        is_own = viewer_id == target_user.id
        viewer_follows = (
            is_following(conn, viewer_id, target_user.id) if viewer_id else False
        )
        lesson_rows = []
        quiz_rows = []
        if settings.get('show_lesson_progress'):
            lesson_rows = lesson_progress_summary(conn, target_user.id, limit=8)
        if settings.get('show_quiz_stats'):
            quiz_rows = quiz_stats_summary(conn, target_user.id, limit=5)
        study_streak = None
        milestones = []
        topics_count = None
        if is_own or settings.get('show_study_streak'):
            study_streak = get_study_streak(conn, target_user.id)
        if is_own or settings.get('show_milestones'):
            milestones = list_user_milestones(conn, target_user.id)
        if is_own or settings.get('show_lesson_progress') or settings.get('show_quiz_stats'):
            topics_count = len(topic_mastery_map(conn, target_user.id))
        can_challenge = False
        can_invite_study_pair = False
        if viewer_id and not is_own and not is_bot_user(target_user):
            can_challenge = not is_blocked(conn, viewer_id, target_user.id)
            can_invite_study_pair = can_challenge

    for item in lesson_rows:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])
        item['lesson_url'] = url_for(
            'topic_page',
            level=item['level'],
            subject=item['subject'],
            topic=item['topic'],
        )
    for item in quiz_rows:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])

    last_topic_url = None
    if activity.get('last_topic_level') and activity.get('last_topic_topic'):
        last_topic_url = url_for(
            'topic_page',
            level=activity['last_topic_level'],
            subject=activity['last_topic_subject'],
            topic=activity['last_topic_topic'],
        )

    last_activity_url = None
    if activity.get('last_activity_level') and activity.get('last_activity_topic'):
        last_activity_url = url_for(
            'topic_page',
            level=activity['last_activity_level'],
            subject=activity['last_activity_subject'],
            topic=activity['last_activity_topic'],
        )

    return {
        'profile_user': target_user,
        'settings': settings,
        'activity': activity,
        'followers_count': followers,
        'following_count': following,
        'is_own_profile': is_own,
        'viewer_follows': viewer_follows,
        'lesson_progress': lesson_rows,
        'quiz_attempts': quiz_rows,
        'last_topic_url': last_topic_url,
        'last_activity_url': last_activity_url,
        'study_streak': study_streak,
        'milestones': milestones,
        'badge_shelf': list(reversed(milestones[-5:])) if milestones else [],
        'topics_count': topics_count,
        'can_challenge': can_challenge,
        'can_invite_study_pair': can_invite_study_pair,
        'is_system_bot': is_bot_user(target_user),
        'avatar': settings.get('avatar') or dict(DEFAULT_AVATAR),
    }


def _mcq_topic_choices():
    from models.qotd import list_mcq_topic_paths

    choices = []
    for level, subject, topic, cfg in list_mcq_topic_paths():
        choices.append({
            'level': level,
            'subject': subject,
            'topic': topic,
            'label': cfg.get('name', topic.replace('_', ' ').title()),
            'value': f'{level}|{subject}|{topic}',
        })
    return choices


def _parse_topic_choice(value):
    parts = (value or '').split('|')
    if len(parts) != 3:
        return None
    return parts[0], parts[1], parts[2]


def _create_challenge_for_users(conn, creator, opponent, level, subject, topic):
    if is_blocked(conn, creator.id, opponent.id):
        raise ValueError('blocked')
    if not _lesson_quiz_available(level, subject, topic):
        raise ValueError('topic_unavailable')
    topic_config = TOPICS[level][subject][topic]
    seed = make_challenge_seed(creator.id, opponent.id, level, subject, topic)
    problems = build_lesson_mcq_quiz(level, subject, topic, topic_config, seed=seed)
    challenge_id = create_challenge(
        conn,
        creator.id,
        opponent.id,
        level,
        subject,
        topic,
        problems,
        seed=seed,
    )
    topic_label = _topic_label(level, subject, topic)
    _notify_challenge_received(conn, opponent.id, creator.handle, challenge_id, topic_label)
    return challenge_id


def _weak_topics_for_user(conn, user_id, *, limit=8, lookback_days=None, external_urls=False):
    items = analyze_weak_topics(
        conn,
        user_id,
        limit=limit,
        lookback_days=lookback_days,
    )
    out = []
    for item in items:
        level, subject, topic = item['level'], item['subject'], item['topic']
        topic_url = url_for('topic_page', level=level, subject=subject, topic=topic)
        lesson_quiz_url = None
        if _lesson_quiz_available(level, subject, topic):
            lesson_quiz_url = url_for(
                'lesson_mcq_quiz',
                level=level,
                subject=subject,
                topic=topic,
            )
        if external_urls:
            topic_url = url_for(
                'topic_page',
                level=level,
                subject=subject,
                topic=topic,
                _external=True,
            )
            if lesson_quiz_url:
                lesson_quiz_url = url_for(
                    'lesson_mcq_quiz',
                    level=level,
                    subject=subject,
                    topic=topic,
                    _external=True,
                )
        enriched = serialize_weak_topic(
            item,
            topic_label=_topic_label(level, subject, topic),
            topic_url=topic_url,
            lesson_quiz_url=lesson_quiz_url,
        )
        out.append(enriched)
    return out


def _revision_queue_for_user(conn, user_id, *, limit=DUE_TODAY_LIMIT, due_only=True, external_urls=False):
    sync_revision_queue(conn, user_id)
    items = list_revision_queue(conn, user_id, limit=limit, due_only=due_only)
    out = []
    for item in items:
        level, subject, topic = item['level'], item['subject'], item['topic']
        topic_url = url_for('topic_page', level=level, subject=subject, topic=topic, _external=external_urls)
        lesson_quiz_url = None
        if _lesson_quiz_available(level, subject, topic):
            lesson_quiz_url = url_for(
                'lesson_mcq_quiz',
                level=level,
                subject=subject,
                topic=topic,
                _external=external_urls,
            )
        out.append(serialize_revision_item(
            item,
            topic_label=_topic_label(level, subject, topic),
            topic_url=topic_url,
            lesson_quiz_url=lesson_quiz_url,
        ))
    return out


def _serialize_reflection(item, *, external_urls=False):
    level, subject, topic = item['level'], item['subject'], item['topic']
    return {
        'id': item['id'],
        'level': level,
        'subject': subject,
        'topic': topic,
        'topic_label': _topic_label(level, subject, topic),
        'difficulty': item.get('difficulty') or 'foundational',
        'source': item['source'],
        'attempt_id': item.get('attempt_id'),
        'prompt_type': item.get('prompt_type'),
        'prompt_type_label': prompt_type_label(item.get('prompt_type')),
        'reflection_text': item.get('reflection_text') or '',
        'created_at': item.get('created_at'),
        'topic_url': url_for(
            'topic_page',
            level=level,
            subject=subject,
            topic=topic,
            _external=external_urls,
        ),
    }


def _skill_gaps_for_user(
    conn,
    user_id,
    *,
    limit=SKILL_GAPS_DEFAULT_LIMIT,
    lookback_days=SKILL_GAPS_LOOKBACK_DAYS,
    external_urls=False,
):
    weak_keys = {
        (item['level'], item['subject'], item['topic'])
        for item in analyze_weak_topics(conn, user_id, limit=50)
    }
    items = analyze_skill_gaps(
        conn,
        user_id,
        limit=limit,
        lookback_days=lookback_days,
    )
    out = []
    for item in items:
        topics_out = []
        overlaps_weak = False
        for topic_item in item.get('topics') or []:
            level, subject, topic = (
                topic_item['level'],
                topic_item['subject'],
                topic_item['topic'],
            )
            key = (level, subject, topic)
            if key in weak_keys:
                overlaps_weak = True
            lesson_quiz_url = None
            if _lesson_quiz_available(level, subject, topic):
                lesson_quiz_url = url_for(
                    'lesson_mcq_quiz',
                    level=level,
                    subject=subject,
                    topic=topic,
                    _external=external_urls,
                )
            topics_out.append({
                **topic_item,
                'topic_label': _topic_label(level, subject, topic),
                'topic_url': url_for(
                    'topic_page',
                    level=level,
                    subject=subject,
                    topic=topic,
                    _external=external_urls,
                ),
                'lesson_quiz_url': lesson_quiz_url,
                'is_weak_topic': key in weak_keys,
            })
        out.append({
            'prompt_type': item['prompt_type'],
            'label': item['label'],
            'reflection_count': item['reflection_count'],
            'topic_count': item['topic_count'],
            'last_reflected_at': item.get('last_reflected_at'),
            'last_reflected_date': (item.get('last_reflected_at') or '')[:10] or None,
            'topics': topics_out,
            'overlaps_weak_topic': overlaps_weak,
        })
    return out


def _revision_plan_scope_options():
    options = []
    for level, subjects in TOPICS.items():
        for subject in subjects:
            options.append({'level': level, 'subject': subject})
    options.sort(key=lambda item: (item['level'], item['subject']))
    return options


def _revision_plan_levels():
    return sorted(TOPICS.keys())


def _revision_plan_subjects_for_level(level):
    try:
        return sorted(TOPICS[level].keys())
    except KeyError:
        return []


def _revision_plan_for_user(conn, user_id, *, external_urls=False):
    plan = revision_plan_for_user(conn, user_id)
    if not plan:
        return None
    enriched_sessions = []
    for session in plan.get('sessions') or []:
        topics_out = []
        for item in session.get('topics') or []:
            level, subject, topic = item['level'], item['subject'], item['topic']
            lesson_quiz_url = None
            if _lesson_quiz_available(level, subject, topic):
                lesson_quiz_url = url_for(
                    'lesson_mcq_quiz',
                    level=level,
                    subject=subject,
                    topic=topic,
                    _external=external_urls,
                )
            topics_out.append({
                **item,
                'topic_label': _topic_label(level, subject, topic),
                'topic_url': url_for(
                    'topic_page',
                    level=level,
                    subject=subject,
                    topic=topic,
                    _external=external_urls,
                ),
                'lesson_quiz_url': lesson_quiz_url,
            })
        enriched_sessions.append({
            'plan_date': session['plan_date'],
            'topics': topics_out,
        })
    return {
        **plan,
        'subject_label': plan['subject'].replace('_', ' ').title(),
        'level_label': plan['level'].replace('_', ' ').upper(),
        'sessions': enriched_sessions,
    }


def _serialize_quiz_attempt_summary(item, *, external_urls=False):
    level, subject, topic = item['level'], item['subject'], item['topic']
    total = item.get('total') or 0
    score = item.get('score') or 0
    return {
        'id': item['id'],
        'level': level,
        'subject': subject,
        'topic': topic,
        'topic_label': _topic_label(level, subject, topic),
        'score': score,
        'total': total,
        'score_pct': round(100.0 * score / total, 1) if total else None,
        'created_at': item.get('created_at'),
        'has_review': bool(item.get('has_review')),
        'topic_url': url_for(
            'topic_page',
            level=level,
            subject=subject,
            topic=topic,
            _external=external_urls,
        ),
        'review_url': url_for(
            'view_quiz_attempt',
            attempt_id=item['id'],
            _external=external_urls,
        ),
    }


def _serialize_quiz_attempt_detail(attempt, *, external_urls=False):
    level, subject, topic = attempt['level'], attempt['subject'], attempt['topic']
    total = attempt.get('total') or 0
    score = attempt.get('score') or 0
    questions = []
    if attempt.get('problems'):
        enriched = enrich_quiz_attempt_problems(attempt['problems'], attempt['answers'])
        for index, problem in enumerate(enriched):
            entry = _quicktest_question_payload(problem, reveal=True)
            raw_answer = str(problem.get('user_answer') or '').strip()
            user_answer = raw_answer.upper()[:1] if problem.get('options') else raw_answer
            correct_answer = (problem.get('correct_answer') or '').strip().upper()[:1]
            entry['index'] = index
            entry['user_answer'] = user_answer
            if problem.get('answered_correctly') is not None:   # graded (a typed answer has no letter to compare)
                entry['correct'] = bool(problem['answered_correctly'])
            else:
                entry['correct'] = bool(user_answer and user_answer == correct_answer)
            questions.append(entry)
    return {
        'id': attempt['id'],
        'level': level,
        'subject': subject,
        'topic': topic,
        'topic_label': _topic_label(level, subject, topic),
        'score': score,
        'total': total,
        'score_pct': round(100.0 * score / total, 1) if total else None,
        'created_at': attempt.get('created_at'),
        'has_review': bool(questions),
        'topic_url': url_for(
            'topic_page',
            level=level,
            subject=subject,
            topic=topic,
            _external=external_urls,
        ),
        'review_url': url_for(
            'view_quiz_attempt',
            attempt_id=attempt['id'],
            _external=external_urls,
        ),
        'questions': questions,
    }


def _serialize_mcq_attempt_summary(item, *, external_urls=False):
    level, subject, topic = item['level'], item['subject'], item['topic']
    payload = {
        'id': item['id'],
        'level': level,
        'subject': subject,
        'topic': topic,
        'topic_label': _topic_label(level, subject, topic),
        'mode': item.get('mode'),
        'difficulty': item.get('difficulty'),
        'user_answer': item.get('user_answer'),
        'correct_answer': item.get('correct_answer'),
        'correct': bool(item.get('correct')),
        'created_at': item.get('created_at'),
        'topic_url': url_for(
            'topic_page',
            level=level,
            subject=subject,
            topic=topic,
            _external=external_urls,
        ),
    }
    if item.get('is_multipart'):
        payload['is_multipart'] = True
        payload['score'] = item.get('score')
        payload['total'] = item.get('total')
    elif item.get('score_total'):
        payload['score'] = item.get('score')
        payload['score_total'] = item.get('score_total')
        payload['total'] = item.get('total') or item.get('score_total')
    return payload


def _checked_part_index(payload, problem, stored_type, part_raw):
    """Which box of a multi-box answer is being checked: the part index the page sent if it names a box with this very
    key, else the one box with this key; None when it cannot be told (the topic rules then stay silent)."""
    if stored_type != 'number_fields':
        return None
    stored = str(problem.get('correct_answer_raw') or '')
    parts = stored.split('\x1e' if '\x1e' in stored else '|')
    raw_index = payload.get('part_index')
    try:
        index = int(raw_index) if raw_index is not None and not isinstance(raw_index, bool) else None
    except (TypeError, ValueError):
        index = None
    if index is not None and 0 <= index < len(parts) and parts[index] == str(part_raw):
        return index
    matches = [k for k, v in enumerate(parts) if v == str(part_raw)]
    return matches[0] if len(matches) == 1 else None


def _api_error(message, status=400, code=None, **extra):
    payload = {'ok': False, 'error': message}
    if code:
        payload['code'] = code
    payload.update(extra)
    return jsonify(payload), status


def _require_rate_limit(action, limit, *, label=None):
    """Return an error response if limited, else (None, remaining)."""
    allowed, remaining = _api_rate_limit(action, limit)
    if not allowed:
        name = label or action.replace('_', ' ')
        return _api_error(
            f'Daily {name} limit reached',
            429,
            'rate_limited',
            rate_limit_remaining=0,
        ), None
    return None, remaining


def _cors_origins():
    raw = os.environ.get('CORS_ORIGINS', '').strip()
    if not raw:
        return frozenset()
    return frozenset(origin.strip() for origin in raw.split(',') if origin.strip())


def _is_api_path(path=None):
    path = path or request.path
    return path.startswith('/api/')


def _legacy_api_response(payload, status=200):
    """JSON response for deprecated /api/* routes (non-v1)."""
    response = jsonify(payload)
    response.status_code = status
    response.headers['Deprecation'] = 'true'
    response.headers['Link'] = '</api/v1/>; rel="successor-version"'
    return response


def _extract_bearer_token():
    auth = request.headers.get('Authorization', '')
    if auth.startswith('Bearer '):
        return auth[7:].strip()
    return None


def _serialize_auth_user(user):
    return {
        'id': user.id,
        'handle': user.handle,
        'email': user.email,
        'created_at': user.created_at,
        'profile_url': _public_profile_url(user.handle),
    }


def _rate_limits_disabled():
    return app.config.get('TESTING') or os.environ.get('PB_TESTING') == '1'


def _auth_rate_limit(action, limit):
    if _rate_limits_disabled():
        return True, limit
    bucket = f'auth:{action}:ip:{_client_ip_hash()}'
    with get_db() as conn:
        allowed, remaining, _count = check_and_increment_rate_limit(conn, bucket, limit)
    return allowed, remaining


def _issue_api_token(conn, user, label=''):
    from datetime import datetime, timedelta, timezone
    expires_at = (datetime.now(timezone.utc) + timedelta(days=90)).replace(microsecond=0).isoformat()
    raw_token, _token_id = create_api_token(conn, user.id, label=label, expires_at=expires_at)
    user.touch_login(conn)
    return raw_token


def _notify_suggestion_received(conn, recipient_id, sender_handle, suggestion_id, topic_label):
    create_notification(
        conn,
        recipient_id,
        NOTIFICATION_SUGGESTION,
        {
            'suggestion_id': suggestion_id,
            'sender_handle': sender_handle,
            'topic_label': topic_label,
        },
    )


def _notify_new_follower(conn, following_id, follower_handle):
    create_notification(
        conn,
        following_id,
        NOTIFICATION_FOLLOW,
        {'follower_handle': follower_handle},
    )


def _notify_challenge_received(conn, opponent_id, creator_handle, challenge_id, topic_label):
    create_notification(
        conn,
        opponent_id,
        NOTIFICATION_CHALLENGE,
        {
            'challenge_id': challenge_id,
            'creator_handle': creator_handle,
            'topic_label': topic_label,
        },
    )


def _notify_challenge_complete(conn, user_id, challenge_id, creator_handle, opponent_handle, creator_score, opponent_score):
    create_notification(
        conn,
        user_id,
        NOTIFICATION_CHALLENGE_COMPLETE,
        {
            'challenge_id': challenge_id,
            'creator_handle': creator_handle,
            'opponent_handle': opponent_handle,
            'creator_score': creator_score,
            'opponent_score': opponent_score,
        },
    )


def _study_pair_error_message(exc):
    code = str(exc)
    messages = {
        'pair_not_found': 'This study buddy invite is no longer available.',
        'invite_not_pending': 'This invite was already accepted or declined.',
        'not_recipient': 'This invite is not for your account.',
        'already_paired': 'You already have a study buddy.',
        'target_paired': 'That user already has a study buddy.',
    }
    return messages.get(code, code.replace('_', ' '))


def _study_pair_api_error(exc):
    code = str(exc)
    status = 404 if code == 'pair_not_found' else 409 if code in (
        'invite_not_pending', 'not_recipient', 'already_paired', 'target_paired',
    ) else 400
    return _api_error(_study_pair_error_message(exc), status, code)


def _notify_study_pair_invite(conn, to_user_id, from_handle, pair_id):
    create_notification(
        conn,
        to_user_id,
        NOTIFICATION_STUDY_PAIR,
        {'pair_id': pair_id, 'from_handle': from_handle},
    )


def _notify_class_invite(conn, to_user_id, from_handle, invite_id, class_name):
    create_notification(
        conn,
        to_user_id,
        NOTIFICATION_CLASS_INVITE,
        {
            'invite_id': invite_id,
            'from_handle': from_handle,
            'class_name': class_name,
        },
    )


def _serialize_notification_item(item, *, conn=None, viewer_id=None):
    payload = item.get('payload') or {}
    ntype = item.get('notification_type', '')
    pair_id = payload.get('pair_id')
    actions = []
    if ntype == NOTIFICATION_SUGGESTION:
        handle = payload.get('sender_handle', 'someone')
        topic = payload.get('topic_label', 'a topic')
        message = f'@{handle} sent you a question on {topic}'
        url = url_for('view_suggestion', suggestion_id=payload.get('suggestion_id'))
    elif ntype == NOTIFICATION_FOLLOW:
        handle = payload.get('follower_handle', 'someone')
        message = f'@{handle} started following you'
        url = url_for('public_profile', handle=handle)
    elif ntype == NOTIFICATION_CHALLENGE:
        handle = payload.get('creator_handle', 'someone')
        topic = payload.get('topic_label', 'a topic')
        message = f'@{handle} challenged you to a quiz on {topic}'
        url = url_for('challenge_detail', challenge_id=payload.get('challenge_id'))
    elif ntype == NOTIFICATION_CHALLENGE_COMPLETE:
        ch_id = payload.get('challenge_id')
        cs = payload.get('creator_score')
        os_ = payload.get('opponent_score')
        message = f'Challenge complete — {cs}/{os_} vs @{payload.get("opponent_handle", "friend")}'
        url = url_for('challenge_detail', challenge_id=ch_id)
    elif ntype == NOTIFICATION_STUDY_PAIR:
        handle = payload.get('from_handle', 'someone')
        message = f'@{handle} invited you to be study buddies'
        url = url_for('public_profile', handle=handle)
        if conn is not None and viewer_id is not None and pair_id:
            row = get_study_pair_row(conn, int(pair_id))
            if (
                row
                and row['status'] == PAIR_PENDING
                and int(row['to_user_id']) == int(viewer_id)
            ):
                actions = ['accept', 'ignore']
                url = None
    elif ntype == NOTIFICATION_CLASS_INVITE:
        handle = payload.get('from_handle', 'someone')
        class_name = payload.get('class_name') or 'a class'
        message = f'@{handle} invited you to join {class_name}'
        url = url_for('student_classes')
    elif ntype == NOTIFICATION_MILESTONE:
        key = payload.get('milestone_key') or ''
        meta = milestone_meta(key) if key else {}
        title = meta.get('title') or str(key).replace('_', ' ').title()
        emoji = meta.get('emoji', '🏅')
        message = f'New badge: {title} {emoji}'
        url = url_for('profile') + '#milestones'
    else:
        message = 'New notification'
        url = url_for('profile')
    return {
        'id': item['id'],
        'type': ntype,
        'message': message,
        'url': url,
        'pair_id': pair_id if ntype == NOTIFICATION_STUDY_PAIR else None,
        'actions': actions,
        'read': item.get('read_at') is not None,
        'created_at': item.get('created_at'),
    }


def _serialize_feed_item(item):
    payload = item.get('payload') or {}
    event_type = item.get('event_type', '')
    handle = item.get('actor_handle', 'someone')
    topic_label = payload.get('topic_label') or 'a topic'
    actor_url = url_for('public_profile', handle=handle)

    if event_type == ACTIVITY_QUIZ_COMPLETED:
        score = payload.get('score')
        total = payload.get('total')
        score_text = f'{score}/{total}' if score is not None and total else 'a quiz'
        message = f'@{handle} scored {score_text} on {topic_label}'
        url = _topic_page_url(
            payload.get('level'),
            payload.get('subject'),
            payload.get('topic'),
        ) or actor_url
        card_type = 'quiz'
        card_label = 'Quiz'
    elif event_type == ACTIVITY_LESSON_STEP_COMPLETED:
        section = payload.get('section_label') or 'a lesson step'
        message = f'@{handle} completed {section} on {topic_label}'
        url = _topic_page_url(
            payload.get('level'),
            payload.get('subject'),
            payload.get('topic'),
        ) or actor_url
        card_type = 'lesson'
        card_label = 'Lesson'
    elif event_type == ACTIVITY_QUESTION_SHARED:
        message = f'@{handle} shared a question on {topic_label}'
        share_id = payload.get('share_id')
        url = (
            url_for('view_shared_question', share_id=share_id)
            if share_id
            else actor_url
        )
        card_type = 'share'
        card_label = 'Share'
    elif event_type == ACTIVITY_TOPIC_OPENED:
        message = f'@{handle} opened {topic_label}'
        url = _topic_page_url(
            payload.get('level'),
            payload.get('subject'),
            payload.get('topic'),
        ) or actor_url
        card_type = 'topic'
        card_label = 'Topic'
    else:
        message = f'@{handle} was active on Problem Bank'
        url = actor_url
        card_type = 'activity'
        card_label = 'Activity'

    return {
        'id': item['id'],
        'type': event_type,
        'card_type': card_type,
        'card_label': card_label,
        'actor_handle': handle,
        'actor_url': actor_url,
        'message': message,
        'url': url,
        'created_at': item.get('created_at'),
        'actor_avatar': parse_avatar(item.get('avatar')),
    }


def _feed_items_for_viewer(viewer_id, filter_name=FEED_FILTER_ALL, limit=50, before_id=None):
    with get_db() as conn:
        raw_items = list_followed_feed(
            conn, viewer_id, filter_name, limit=limit, before_id=before_id
        )
        items = []
        for item in raw_items:
            if item.get('event_type') == ACTIVITY_QUESTION_SHARED:
                payload = item.get('payload') or {}
                share_id = payload.get('share_id')
                if not share_id:
                    continue
                share = get_shared_question(conn, share_id)
                if not share:
                    continue
                if not can_view_share(
                    conn,
                    viewer_id,
                    item.get('user_id'),
                    item.get('visibility'),
                ):
                    continue
            items.append(_serialize_feed_item(item))
        return items


def _qotd_challenge_for_viewer(viewer_id, filter_name=FEED_FILTER_ALL, before_id=None):
    if normalize_feed_filter(filter_name) != FEED_FILTER_ALL:
        return None
    if before_id is not None:
        return None
    with get_db() as conn:
        return qotd_challenge_card(conn, viewer_id)


def _settings_to_json(settings):
    return {
        'profile_visibility': settings.get('profile_visibility', VISIBILITY_FOLLOWERS),
        'show_member_since': bool(settings.get('show_member_since', True)),
        'show_last_topic': bool(settings.get('show_last_topic', False)),
        'show_last_activity': bool(settings.get('show_last_activity', False)),
        'show_lesson_progress': bool(settings.get('show_lesson_progress', False)),
        'show_quiz_stats': bool(settings.get('show_quiz_stats', False)),
        'show_shared_questions': bool(settings.get('show_shared_questions', True)),
        'auto_share_quiz': bool(settings.get('auto_share_quiz', False)),
        'auto_share_lesson': bool(settings.get('auto_share_lesson', False)),
        'default_share_visibility': settings.get('default_share_visibility', VISIBILITY_FOLLOWERS),
        'show_study_streak': bool(settings.get('show_study_streak', False)),
        'show_milestones': bool(settings.get('show_milestones', False)),
        'email_weekly_digest': bool(settings.get('email_weekly_digest', False)),
        'show_accuracy_leaderboard': bool(settings.get('show_accuracy_leaderboard', True)),
        'sound_enabled': bool(settings.get('sound_enabled', False)),
        'theme_preference': normalize_theme_preference(
            settings.get('theme_preference', THEME_SYSTEM)
        ),
        'motion_preference': normalize_motion_preference(
            settings.get('motion_preference', MOTION_SYSTEM)
        ),
        'zorp_sound': normalize_zorp_sound(settings.get('zorp_sound', ZORP_SOUND_OFF)),
        # E11 Phase 1: how big celebrations are, and the 10/10 stage as a card (the quiet link on that stage)
        'celebration_mode': normalize_celebration_mode(settings.get('celebration_mode', CELEBRATION_FULL)),
        'perfect_as_card': bool(settings.get('perfect_as_card', False)),
        'avatar': parse_avatar(settings.get('avatar')),
        # E10 phase 6b: Zorp's wardrobe choice; None = never chose (the automatic look). Owner only, like the other display settings.
        'zorp_outfit': zorp_wardrobe.parse_outfit(settings.get('zorp_outfit_json', settings.get('zorp_outfit'))),
        'guide': public_guide_state(
            settings.get('guide') if isinstance(settings.get('guide'), dict)
            else settings.get('guide_json')
        ),
    }


def _avatar_from_request_data(data, existing=None):
    current = parse_avatar(existing)
    if not isinstance(data, dict):
        return current
    if 'avatar' in data and data['avatar'] is not None:
        return parse_avatar(data['avatar'])
    patch = dict(current)
    if data.get('avatar_face'):
        patch['face'] = data['avatar_face']
    if data.get('avatar_bg'):
        patch['bg'] = data['avatar_bg']
    if 'avatar_extra' in data:
        patch['extra'] = data['avatar_extra'] or ''
    return parse_avatar(patch)


def _save_avatar_for_user(conn, user_id, avatar, *, previous=None):
    return apply_avatar_extra_policy(conn, user_id, avatar, previous=previous)


def _normalize_share_visibility(value):
    if value in VISIBILITY_CHOICES:
        return value
    return VISIBILITY_FOLLOWERS


def _problem_from_session_payload():
    payload = session.get('last_problem_payload')
    if not payload or not isinstance(payload.get('problem'), dict):
        return None
    level = payload['level']
    subject = payload['subject']
    topic = payload['topic']
    mode = normalize_mode(payload.get('mode', 'standard'))
    difficulty = payload.get('difficulty', 'foundational')
    problem = dict(payload['problem'])
    variant_name = payload.get('variant_name') or problem.get('variant_name')
    if variant_name:
        problem['variant_name'] = variant_name
    if not _topic_path_valid(level, subject, topic) or not problem.get('question'):
        return None
    return {
        'level': level,
        'subject': subject,
        'topic': topic,
        'mode': mode,
        'difficulty': difficulty,
        'problem': problem,
    }


def _record_user_activity(user_id, event_type, payload, visibility=VISIBILITY_FOLLOWERS):
    with get_db() as conn:
        record_activity_event(conn, user_id, event_type, payload, visibility)


def _freeze_count(conn, user_id):
    row = conn.execute('SELECT COUNT(*) AS n FROM user_streak_freezes WHERE user_id = ?', (user_id,)).fetchone()
    return int(row['n'] or 0) if row else 0


def _record_study_activity(user_id):
    """Record today as a study day and award any badges earned. Returns the new badge keys; they are also handed to
    the response (`new_milestones` in a JSON body, the page data island, or the session for the next page).
    E10 phase 5: a weekly streak skip used by this study day becomes a toast moment."""
    if not user_id:
        return []
    with get_db() as conn:
        last = conn.execute('SELECT MAX(study_date) AS d FROM user_study_days WHERE user_id = ?', (user_id,)).fetchone()
        last_day = last['d'] if last else None
        freezes_before = _freeze_count(conn, user_id)
        streak_after = record_study_day(conn, user_id)
        used_skip = _freeze_count(conn, user_id) > freezes_before
        earned = evaluate_milestones(conn, user_id)
    _note_new_milestones(user_id, earned)
    if used_skip:
        _note_moment(user_id, {'type': 'toast', 'id': f'toast:skip:{current_day_key()}', 'kind': 'streak_skip'})
    # E11 Phase 1 (plan 2.2): the first study day after WELCOME_BACK_DAYS or more away is a kind corner card (never guilt). When a
    # weekly skip kept the streak, its own card says so and this one is not added.
    away = _days_since(last_day)
    if away >= WELCOME_BACK_DAYS and not used_skip:
        kept = int((streak_after or {}).get('current') or 0) > 1
        _note_moment(user_id, {'type': 'toast', 'id': f'toast:back:{current_day_key()}',
                               'kind': 'welcome_back_kept' if kept else 'welcome_back'})
    return earned


def _days_since(day_key):
    """Whole UTC days from an ISO date (a study day) to today; 0 for none or a bad value."""
    try:
        return max(0, (datetime.now(timezone.utc).date() - date.fromisoformat(str(day_key))).days) if day_key else 0
    except ValueError:
        return 0


def _record_set_work_answer(assignment_id, work=None):
    """A set-work question answered for the first time (answers can only be given once): one effort point (a private
    activity event, never in a feed) and a study day, so streaks and badges move. E10 phase 4, owner's answer 11.
    E10 phase 5: the real point is shown as a "+1 XP" float, and the last answer of an assignment is a toast moment."""
    if not current_user.is_authenticated:
        return
    with get_db() as conn:
        record_activity_event(
            conn,
            current_user.id,
            ACTIVITY_SET_WORK_ANSWERED,
            {'assignment_id': int(assignment_id)},
            VISIBILITY_PRIVATE,
        )
    _record_study_activity(current_user.id)
    n = int(assignment_id)
    _note_moment(current_user.id, {'type': 'micro', 'id': f'micro:xp:setwork:{n}:{secrets.token_hex(2)}', 'kind': 'xp',
                                   'points': effort_weight(ACTIVITY_SET_WORK_ANSWERED)})
    if isinstance(work, dict) and work.get('status') == STATUS_COMPLETE:
        _note_moment(current_user.id, {'type': 'toast', 'id': f'toast:setwork:{n}', 'kind': 'set_work_done'})


def _note_quiz_finished(user_id, level, subject, topic, score, total, attempt_id, *, wrong, retry_mode=False, kind='lesson'):
    """E10 phase 5: the moment a finished quiz earns (plan B4). One of:
    * retry run with every question right: toast "All fixed.";
    * a perfect lesson quiz (every answer right, at least 3 questions): the full-screen perfect moment, unless this very request
      earned a topic ninja or topic master badge, whose stage already says it (the badge plays alone, no second stage and no toast);
    * a new personal best on the topic (against the pupil's own earlier attempts only): a toast with the Retry link;
    * otherwise a toast with the score and a Retry link. Quick Test: a toast with the marks.
    Only for a signed-in pupil whose attempt was saved (attempt_id)."""
    total = int(total or 0)
    score = int(score or 0)
    if not attempt_id or total <= 0 or not current_user.is_authenticated or current_user.id != user_id:
        return
    aid = int(attempt_id)
    wrong = max(0, int(wrong))
    done = wrong == 0 and score >= total
    if retry_mode and done:
        _note_moment(user_id, {'type': 'toast', 'id': f'toast:retry:{aid}', 'kind': 'retry_cleared'})
        return
    if kind == 'lesson' and not retry_mode and done and total >= 3:
        badges = getattr(g, 'pb_new_ms', None) or []
        if not any(str(k).startswith(_PERFECT_BADGE_PREFIXES) or k in _PERFECT_BADGE_KEYS for k in badges):
            _note_moment(user_id, {'type': 'perfect', 'id': f'perfect:{aid}', 'score': score, 'total': total})
        return
    base = {'type': 'toast', 'id': f'toast:quiz:{aid}', 'score': score, 'total': total, 'wrong': wrong}
    if kind == 'quicktest':
        # E11 Phase 4 (plan 4.2): a perfect Quick Test gets its own "Full marks" card; it does not count for the Full marks badges
        _note_moment(user_id, dict(base, kind='quicktest_perfect' if done else 'quicktest_done'))
        return
    best = False
    if not retry_mode and not done:
        with get_db() as conn:
            best = personal_best_quiz(conn, user_id, level, subject, topic, score, total)
    _note_moment(user_id, dict(base, kind='personal_best' if best else 'quiz_done'))


def _note_daily_answered(user_id, day_key, correct):
    """E10 phase 5: the Daily answer is a micro moment (Zorp's small reaction when right); answering on all seven days of the
    calendar week (Monday to Sunday, UTC) is a toast, once per week."""
    _note_moment(user_id, {'type': 'micro', 'id': f'micro:daily:{day_key}', 'kind': 'daily', 'correct': bool(correct)})
    try:
        today = date.fromisoformat(day_key)
    except ValueError:
        return
    monday = today - timedelta(days=today.weekday())
    keys = [(monday + timedelta(days=i)).isoformat() for i in range(7)]
    with get_db() as conn:
        row = conn.execute(
            f"SELECT COUNT(*) AS n FROM qotd_attempts WHERE user_id = ? AND day_key IN ({','.join('?' * 7)})",
            (user_id, *keys),
        ).fetchone()
    if int(row['n'] or 0) >= 7:
        y, w, _ = today.isocalendar()
        _note_moment(user_id, {'type': 'toast', 'id': f'toast:qotd_week:{y}w{w}', 'kind': 'daily_week'})


def _topic_page_url(level, subject, topic):
    if level and subject and topic:
        return url_for('topic_page', level=level, subject=subject, topic=topic)
    return None


def _activity_field(activity, prefix, show):
    if not show:
        return None
    label = activity.get(f'{prefix}_label')
    if not label:
        return None
    return {
        'label': label,
        'url': _topic_page_url(
            activity.get(f'{prefix}_level'),
            activity.get(f'{prefix}_subject'),
            activity.get(f'{prefix}_topic'),
        ),
        'at': activity.get(f'{prefix}_at'),
    }


def _build_public_profile_json(target_user, viewer_id=None):
    context = _build_public_profile_context(target_user, viewer_id)
    if context is None:
        return None

    settings = context['settings']
    activity = context['activity']
    profile = {
        'handle': target_user.handle,
        'followers_count': context['followers_count'],
        'following_count': context['following_count'],
        'is_own_profile': context['is_own_profile'],
        'viewer_follows': context['viewer_follows'],
        'avatar': parse_avatar(context.get('avatar') or settings.get('avatar')),
    }
    if settings.get('show_member_since'):
        created = target_user.created_at or ''
        profile['member_since'] = created[:10] if created else None
    if settings.get('show_last_topic') or settings.get('show_last_activity'):
        profile['activity'] = {
            'last_topic': _activity_field(activity, 'last_topic', settings.get('show_last_topic')),
            'last_activity': _activity_field(
                activity,
                'last_activity',
                settings.get('show_last_activity'),
            ),
        }
    if settings.get('show_lesson_progress'):
        profile['lesson_progress'] = [
            {
                'level': item['level'],
                'subject': item['subject'],
                'topic': item['topic'],
                'topic_label': item['topic_label'],
                'lesson_url': item['lesson_url'],
                'section_key': item.get('section_key'),
                'section_label': item.get('section_label'),
                'completed_count': item.get('completed_count', 0),
                'updated_at': item.get('updated_at'),
            }
            for item in context['lesson_progress']
        ]
    if settings.get('show_quiz_stats'):
        profile['quiz_attempts'] = [
            {
                'level': item['level'],
                'subject': item['subject'],
                'topic': item['topic'],
                'topic_label': item['topic_label'],
                'created_at': item['created_at'],
            }
            for item in context['quiz_attempts']
        ]
    if context.get('study_streak') is not None and (
        context['is_own_profile'] or settings.get('show_study_streak')
    ):
        profile['study_streak'] = context['study_streak']
    if context.get('topics_count') is not None:
        profile['topics_count'] = context['topics_count']
    if context.get('milestones') and (
        context['is_own_profile'] or settings.get('show_milestones')
    ):
        profile['milestones'] = context['milestones']
        profile['badge_shelf'] = context.get('badge_shelf') or []
    return profile


def _resolve_active_user_by_handle(handle):
    with get_db() as conn:
        target = get_user_by_handle(conn, normalize_handle(handle))
    if not target or not target.is_active:
        return None
    return target


def _serialize_user_search_results(rows):
    serialized = []
    for item in rows:
        entry = {
            'handle': item['handle'],
            'profile_url': _public_profile_url(item['handle']),
            'profile_accessible': item['profile_accessible'],
        }
        if item.get('member_since'):
            entry['member_since'] = item['member_since']
        if 'viewer_follows' in item:
            entry['viewer_follows'] = item['viewer_follows']
        entry['avatar'] = parse_avatar(item.get('avatar'))
        serialized.append(entry)
    return serialized


def _unified_search(query, viewer_id=None, limit_topics=8, limit_users=8):
    normalized = (query or '').strip()
    if len(normalized) < 2:
        return normalized.lower(), [], [], 'Enter at least 2 characters to search.'

    topics = _search_topics(normalized, limit=limit_topics) if limit_topics > 0 else []
    with get_db() as conn:
        users = search_users_by_handle(
            conn,
            normalized,
            viewer_id=viewer_id,
            limit=limit_users,
            exclude_user_id=viewer_id,
        )
    return normalized.lower(), topics, users, None


def _lesson_meta_for_topic(level, subject, topic, *, quiz_review=False):
    if not level or not subject or not topic:
        return None
    try:
        topic_data = TOPICS[level][subject][topic]
    except KeyError:
        return None
    meta = {
        'level': level,
        'subject': subject,
        'topic': topic,
        'topicTitle': topic_data.get('name', topic),
    }
    if quiz_review:
        meta['quizReview'] = True
    elif _lesson_quiz_available(level, subject, topic):
        meta['quizUrl'] = url_for(
            'lesson_mcq_quiz',
            level=level,
            subject=subject,
            topic=topic,
        )
        meta['quizCount'] = sum(count for _, count in LESSON_QUIZ_MIX)
    meta['practiceUrl'] = url_for(
        'index',
        level=level,
        subject=subject,
        topic=topic,
        mode='standard',
        difficulty='foundational',
    )
    return meta


def _topic_path_valid(level, subject, topic):
    try:
        TOPICS[level][subject][topic]
        return True
    except (KeyError, TypeError):
        return False


def _resolve_buddy_path(level, subject, topic):
    """Return canonical (level, subject, topic) or None. Infers subject if omitted."""
    level = (level or '').strip()
    subject = (subject or '').strip()
    topic = (topic or '').strip()
    if not level or not topic:
        return None
    level_key = next((lv for lv in TOPICS if str(lv).lower() == level.lower()), None)
    if level_key is None:
        return None
    matches = []
    for sub, topics in (TOPICS.get(level_key) or {}).items():
        if not isinstance(topics, dict):
            continue
        slug = next((key for key in topics if str(key).lower() == topic.lower()), None)
        if slug is None:
            continue
        if subject and str(sub).lower() != subject.lower():
            continue
        matches.append((level_key, sub, slug))
    if matches:
        return matches[0]
    if subject:
        return _resolve_buddy_path(level, '', topic)
    return None


def _buddy_page_from_location(path, query=''):
    path = (path or '').strip() or '/'
    query = (query or '').lstrip('?')
    parts = [item for item in path.split('/') if item]
    if len(parts) >= 4 and parts[0] in ('topic', 'lesson-quiz'):
        return _resolve_buddy_path(parts[1], parts[2], parts[3])
    parsed_q = parse_qs(query, keep_blank_values=True)
    topic = (parsed_q.get('topic') or [''])[0]
    if topic and (not parts or path in ('/', '')):
        return _resolve_buddy_path(
            (parsed_q.get('level') or ['gcse'])[0],
            (parsed_q.get('subject') or [''])[0],
            topic,
        )
    return None


def _buddy_page_from_request():
    resolved = _resolve_buddy_path(
        request.args.get('level'),
        request.args.get('subject'),
        request.args.get('topic'),
    )
    if resolved:
        return resolved
    header = (request.headers.get('X-PB-Buddy-Path') or '').strip()
    if header:
        path, _, query = header.partition('?')
        resolved = _buddy_page_from_location(path, query)
        if resolved:
            return resolved
    ref = request.referrer or request.headers.get('Referer') or ''
    if ref:
        parsed = urlparse(ref)
        resolved = _buddy_page_from_location(parsed.path, parsed.query)
        if resolved:
            return resolved
    return None


def _lesson_render_spec(level, subject, topic):
    """Return (template_name, context) for a lesson page, or None if unavailable."""
    try:
        topic_data = TOPICS[level][subject][topic]
    except KeyError:
        return None

    if level == 'alevel' and subject == 'physics' and topic == 'photoelectric':
        return (
            'alevel_physics_photoelectric_lesson.html',
            {
                'p1': lesson_problem(aqa_pe_basic),
                'p2': lesson_problem(aqa_pe_threshold_frequency),
                'p3': lesson_problem(aqa_pe_photoelectric_equation),
                'p4': lesson_problem(aqa_pe_stopping_potential),
                'p5': lesson_problem(aqa_pe_debroglie),
            },
        )

    if level == 'alevel' and subject == 'physics' and topic == 'magnetism':
        return (
            'alevel_physics_magnetism_lesson.html',
            {
                'p1': aqa_mag_motor_effect(),
                'p2': aqa_mag_particle_path(),
                'p3': aqa_mag_flux_linkage(),
                'p4': aqa_mag_faradays_law(),
                'p5': aqa_mag_transformers(),
            },
        )

    if level == 'gcse' and subject == 'physics' and topic == 'radioactivity':
        return (
            'gcse_physics_radioactivity_lesson.html',
            {
                'p1': lesson_problem(rad_found_atom_structure),
                'p2': lesson_problem(rad_inter_alpha_equation),
                'p3': lesson_problem(rad_diff_compare_alpha_beta_gamma),
            },
        )

    if _is_eursc_maths67(level, subject):
        # European School S6-S7 maths (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md): every topic is a lesson
        name = eursc_maths67.template_name(topic)
        try:
            app.jinja_env.get_template(name)
        except TemplateNotFound:
            return None
        return name, _maths67_topic_context(topic, topic_data)

    custom = f'{level}_{subject}_{topic}_lesson.html'
    try:
        app.jinja_env.get_template(custom)
        extra = {}
        if _is_eursc_maths(level, subject):
            # European School maths lessons (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 5): the pupil's course decides which
            # sections are marked as the other course's, so the lesson gets the topic page's course context
            extra.update(_eursc_maths_topic_context(topic, topic_data))
        if level == 'eursc' and subject == 'science' and topic == 'measurement':
            extra['ruler_fig'] = ruler_scale(4.7)
            extra['accuracy_fig'] = accuracy_targets()
        if level == 'eursc' and subject == 'science' and topic == 'science_lab':
            extra['science_lab_bench'] = lab_bench()
        if level == 'eursc' and subject == 'science' and topic == 'water_substances':
            extra['particle_states'] = particle_states()
        if level == 'eursc' and subject == 'science' and topic == 'cooking_acid':
            extra['ph_scale_fig'] = ph_scale()
        if level == 'eursc' and subject == 'science' and topic == 'movement':
            extra['dt_graph'] = distance_time_graph()
        if level == 'eursc' and subject == 'science' and topic == 'forces_sport':
            extra['force_pair_fig'] = force_pair()
        if level == 'eursc' and subject == 'science' and topic == 'breathing':
            extra['circulation_fig'] = circulation_boxes()
        if level == 'eursc' and subject == 'science' and topic == 'sport_health':
            extra['muscle_pair_fig'] = antagonistic_pair()
        if level == 'eursc' and subject == 'science' and topic == 'reproductive_anatomy':
            extra['organ_labels_fig'] = organ_labels()
            extra['cycle_fig'] = menstrual_cycle_steps()
        if level == 'eursc' and subject == 'science' and topic == 'solar_system':
            extra['earth_sun_moon_fig'] = earth_sun_moon()
            extra['solar_scale_fig'] = solar_scale()
        if level == 'eursc' and subject == 'science' and topic == 'light_telescopes':
            extra['reflection_fig'] = reflection_rays()
        if level == 'eursc' and subject == 'science' and topic == 'atoms_molecules':
            extra['atom_molecule_fig'] = atom_molecule_boxes()
        if level == 'eursc' and subject == 'science' and topic == 'healthy_living':
            extra['habit_bars_fig'] = habit_bars()
        if level == 'eursc' and subject == 'science' and topic == 'infectious_disease':
            extra['infection_chain_fig'] = infection_chain()
            extra['outbreak_fig'] = outbreak_bars()
        if level == 'eursc' and subject == 'science' and topic == 'tobacco':
            extra['outbreak_fig'] = outbreak_bars()
        if level == 'eursc' and subject == 'science' and topic == 'vision':
            extra['eye_fig'] = eye_boxes()
        if level == 'eursc' and subject == 'science' and topic == 'hearing':
            extra['ear_fig'] = ear_boxes()
        if level == 'eursc' and subject == 'science' and topic == 'proprioception_balance':
            extra['canal_fig'] = canal_boxes()
        if level == 'eursc' and subject == 'science' and topic == 'nonhuman_senses':
            extra['signal_fig'] = signal_detect()
        if level == 'eursc' and subject == 'science' and topic == 'force_work_machines':
            extra['lever_fig'] = lever_boxes()
            extra['force_vectors_fig'] = force_vectors()
            extra['simple_machines_fig'] = simple_machines()
            extra['ramp_fig'] = ramp_tradeoff()
            extra['work_fd_fig'] = work_fd()
            extra['body_lever_fig'] = body_lever()
        if level == 'eursc' and subject == 'science' and topic == 'energy':
            extra['sankey_fig'] = sankey_bars()
        if level == 'eursc' and subject == 'science' and topic == 'electrostatics':
            extra['charge_fig'] = charge_pair()
        if level == 'eursc' and subject == 'science' and topic == 'electric_current':
            extra['circuit_fig'] = circuit_boxes()
        if level == 'eursc' and subject == 'science' and topic == 'magnetism':
            extra['magnet_fig'] = magnet_poles()
        if level == 'eursc' and subject == 'science' and topic == 'food_environment':
            extra['lifecycle_fig'] = lifecycle_boxes()
        if level == 'eursc' and subject == 'science' and topic == 'ecosystems_cycles':
            extra['trophic_fig'] = trophic_boxes()
            extra['water_cycle_fig'] = water_cycle_steps()
            extra['carbon_cycle_fig'] = carbon_cycle_steps()
        if level == 'eursc' and subject == 'science' and topic == 'ecosystem_characteristics':
            extra['factor_fig'] = factor_boxes()
        if level == 'eursc' and subject == 'science' and topic == 'classification_biodiversity':
            extra['key_fig'] = key_boxes()
        return custom, extra
    except TemplateNotFound:
        pass

    if _is_eursc_maths(level, subject):
        return 'eursc_maths_topic.html', _eursc_maths_topic_context(topic, topic_data)

    content = get_topic_content(level, subject, topic)
    if not content:
        return None
    return (
        'topic.html',
        {
            'content': content,
            'level': level,
            'subject': subject,
            'topic': topic,
            'supports_lesson_quiz': _lesson_quiz_available(level, subject, topic),
        },
    )


def _eursc_maths_topic_context(topic, cfg):
    """The European School maths topic context: the pupil's course, what the syllabus asks in it, and the ways to
    practise it. The lessons (Phase 5) use it for the course switch and the other course's sections;
    ``eursc_maths_topic.html`` (Phase 1) shows it for a topic that has no lesson."""
    view = _maths_course_view(f'/topic/eursc/maths/{topic}')
    courses = cfg.get('courses', ())
    course = view['current'] if view['current'] in courses else courses[0]
    lines = [ln['text'] for ln in eursc_maths.syllabus_lines(topic, course)]
    year = cfg['placement'][course]
    lesson_courses = [{'id': c, 'short': eursc_maths_course.SHORT[c], 'label': eursc_maths_course.LABELS[c],
                       'year': YEAR_LABELS.get(cfg['placement'][c], cfg['placement'][c].upper())} for c in courses]
    return {
        'topic_cfg': cfg,
        'level': 'eursc',
        'subject': 'maths',
        'topic': topic,
        'course': course,
        'course_label': eursc_maths_course.LABELS[course],
        'other_course_only': view['current'] not in courses,
        'year_label': YEAR_LABELS.get(year, year.upper()),
        'syllabus_lines': lines,
        'maths_course': view,
        'lesson_courses': lesson_courses,
        'supports_lesson_quiz': _lesson_quiz_available('eursc', 'maths', topic),
    }


def _maths67_topic_context(topic, cfg):
    """An S6-S7 lesson's context: its course and year, its syllabus lines and its practice (partials/eursc_maths67_lesson
    .html reads it)."""
    course = cfg['courses'][0]
    year = cfg['placement'][course]
    return {
        'topic_cfg': cfg,
        'level': 'eursc',
        'subject': 'maths67',
        'topic': topic,
        'course': course,
        'course_short': eursc_maths67.SHORT[course],
        'course_label': eursc_maths67.LABELS[course],
        'year_label': YEAR_LABELS.get(year, year.upper()),
        'syllabus_lines': [line.text for line in eursc_maths67.syllabus_lines(topic)],
        'supports_lesson_quiz': _lesson_quiz_available('eursc', 'maths67', topic),
        'quick_check': lambda item_id: eursc_maths67.bank.quick_check(topic, item_id),
    }


def _render_lesson_html(level, subject, topic):
    spec = _lesson_render_spec(level, subject, topic)
    if not spec:
        return None
    template_name, context = spec
    return render_template(template_name, **context)


def _lesson_api_metadata(level, subject, topic):
    try:
        topic_data = TOPICS[level][subject][topic]
    except KeyError:
        return None
    return {
        'level': level,
        'subject': subject,
        'topic': topic,
        'title': topic_data.get('name', topic.replace('_', ' ').title()),
        'topic_url': url_for('topic_page', level=level, subject=subject, topic=topic),
        'supports_lesson_quiz': _lesson_quiz_available(level, subject, topic),
        'lesson_quiz_url': (
            url_for('lesson_mcq_quiz', level=level, subject=subject, topic=topic)
            if _lesson_quiz_available(level, subject, topic)
            else None
        ),
        'lesson_quiz_api': (
            url_for('api_v1_lesson_quiz_start')
            if _lesson_quiz_available(level, subject, topic)
            else None
        ),
        'progress_enabled': True,
    }


def _quicktest_question_payload(problem, *, reveal=False):
    payload = _problem_client_payload(problem)
    if not reveal:
        payload.pop('solution_html', None)
        payload.pop('hint_html', None)
    return payload


def _lesson_quiz_question_payload(problem, *, reveal=False):
    payload = _quicktest_question_payload(problem, reveal=reveal)
    if not reveal:
        payload.pop('correct_answer', None)
        payload.pop('correct_answer_raw', None)
    return payload


def _quicktest_session_summary(data, session_id):
    idx = int(data.get('index', 0))
    total = len(data.get('problems') or [])
    return {
        'session_id': session_id,
        'topic_name': data.get('topic_name'),
        'level': data.get('level'),
        'subject': data.get('subject'),
        'topic': data.get('topic'),
        'mode': data.get('mode'),
        'difficulty': data.get('difficulty'),
        'current': min(idx + 1, total) if total else 0,
        'total': total,
        'finished': idx >= total and total > 0,
    }


def _quicktest_answer_from_form(problem, form):
    """Capture MCQ choice or free-response check state when advancing Quick Test."""
    user_answer = (form.get('qt_user_answer') or '').strip()
    checked = (form.get('qt_checked') or '').strip() == '1'
    correct_flag = (form.get('qt_correct') or '').strip()
    score_raw = (form.get('qt_score') or '').strip()
    score_total_raw = (form.get('qt_score_total') or '').strip()
    score = None
    score_total = None
    if score_total_raw.isdigit():
        score_total = int(score_total_raw)
        if score_raw.isdigit():
            score = int(score_raw)

    if problem.get('options'):
        correct_letter = (problem.get('correct_answer') or '').strip().upper()[:1]
        user_letter = user_answer.upper()[:1]
        return {
            'user_answer': user_letter or None,
            'correct_answer': correct_letter or None,
            'correct': bool(user_letter and correct_letter and user_letter == correct_letter),
            'checked': bool(user_letter),
        }

    if not problem.get('correct_answer_raw'):
        return {
            'user_answer': user_answer or None,
            'correct': None,
            'checked': checked,
        }

    if user_answer and (problem.get('answer_type') or '') == 'number_fields':
        from generators.shared.answer_checkers import check_number_fields
        from generators.shared.answer_units import problem_question_text

        try:
            result = check_number_fields(
                str(problem.get('correct_answer_raw')),
                user_answer,
                field_types=problem.get('answer_field_types'),
                question=problem_question_text(problem),
            )
        except (TypeError, ValueError):
            result = None
        if result is not None:
            return {
                'user_answer': user_answer,
                'correct': bool(result.get('correct')),
                'checked': True,
                'score': result.get('score'),
                'score_total': result.get('score_total'),
            }

    correct = None
    if correct_flag == '1':
        correct = True
    elif correct_flag == '0':
        correct = False
    return {
        'user_answer': user_answer or None,
        'correct': correct,
        'checked': checked,
        'score': score,
        'score_total': score_total,
    }


def _quicktest_results_summary(problems, answers):
    """Score tallies for auto-graded Quick Test questions (MCQ + free response)."""
    mcq_score = 0
    mcq_total = 0
    graded_score = 0
    graded_total = 0
    checked_total = 0

    for i, problem in enumerate(problems):
        answer = answers[i] if i < len(answers) else {}
        is_mcq = bool(problem.get('options'))
        is_graded_fr = bool(problem.get('correct_answer_raw')) and not is_mcq

        if is_mcq:
            mcq_total += 1
            if answer.get('correct'):
                mcq_score += 1
        elif is_graded_fr:
            if answer.get('score_total'):
                graded_total += int(answer['score_total'])
                graded_score += int(answer.get('score') or 0)
            else:
                graded_total += 1
                if answer.get('checked'):
                    checked_total += 1
                if answer.get('correct'):
                    graded_score += 1

    return {
        'mcq_score': mcq_score,
        'mcq_total': mcq_total,
        'graded_score': graded_score,
        'graded_total': graded_total,
        'checked_total': checked_total,
    }


def _quicktest_answer_is_wrong(problem, answer):
    """Whether a completed Quick Test question should be offered for retry."""
    answer = answer or {}
    if problem.get('options'):
        return not answer.get('correct')
    if problem.get('correct_answer_raw'):
        if not answer.get('checked'):
            return True
        score_total = answer.get('score_total')
        if score_total:
            return int(answer.get('score') or 0) < int(score_total)
        return not answer.get('correct')
    return False


def _quicktest_wrong_count(problems, answers):
    wrong = 0
    for i, problem in enumerate(problems):
        answer = answers[i] if i < len(answers) else {}
        if _quicktest_answer_is_wrong(problem, answer):
            wrong += 1
    return wrong


_SESSION_PROBLEM_DROP_KEYS = frozenset({
    'diagram_svg', 'figure_svg', 'svg', 'image_svg', 'graph_svg',
    'solution_html', 'hint_html', 'question_html',
})


def _slim_problem_for_session(problem):
    """Drop bulky SVG/HTML fields so cookie sessions stay under the size limit.

    A question cut here keeps its visible words for the unit rules (``answer_units.UNITS_TEXT_KEY``): a drawn question
    puts 6 to 11 KB of SVG before the words that ask for the answer, so the cut copy alone lost "in centimetres" and
    the checks on Quick Test, saved, shared, suggestion and lesson-quiz pages read a different question from practice
    (whole-change review A2, 2026-10-29). The tag-free text is smaller than the markup it replaces in the cookie.
    """
    from generators.shared.answer_units import UNITS_TEXT_KEY, units_source_text

    if not isinstance(problem, dict):
        return problem
    slim = {}
    for key, value in problem.items():
        if key in _SESSION_PROBLEM_DROP_KEYS:
            continue
        if key in ('solution', 'hint', 'question') and isinstance(value, str) and len(value) > 4000:
            slim[key] = value[:4000]
            if key == 'question' and not problem.get(UNITS_TEXT_KEY):
                slim[UNITS_TEXT_KEY] = units_source_text(value)
        else:
            slim[key] = value
    return slim


def _sync_last_problem_payload(problem, *, level, subject, topic, mode, difficulty, source=None):
    """Keep session check API aligned with the problem currently on screen.

    ``source='quicktest'`` marks a Quick Test question: the check route gives it the one-line hint but never the
    bigger-hint ladder (docs/GCSE_MATHS_HINTS.md D1c).
    """
    session['last_problem_payload'] = {
        'level': level,
        'subject': subject,
        'topic': topic,
        'mode': mode,
        'difficulty': difficulty,
        'variant_name': problem.get('variant_name'),
        'problem': _slim_problem_for_session(problem),
    }
    if source:
        session['last_problem_payload']['source'] = source
    session.modified = True


def _finalize_quicktest_session(data):
    """Save completed Quick Test scores to the user's profile (once per session)."""
    if data.get('attempt_id'):
        return data['attempt_id']

    problems = data.get('problems') or []
    answers = list(data.get('answers') or [])
    summary = _quicktest_results_summary(problems, answers)
    score = summary['mcq_score'] + summary['graded_score']
    total = summary['mcq_total'] + summary['graded_total']
    data['score'] = score
    data['quicktest_total'] = total

    attempt_id = None
    if current_user.is_authenticated and total > 0:
        with get_db() as conn:
            attempt_id = record_quiz_attempt(
                conn,
                current_user.id,
                data.get('level', 'gcse'),
                data.get('subject', 'physics'),
                data.get('topic', 'forces'),
                score,
                total,
                answers,
                problems,
                is_retry=bool(data.get('retry_mode')),
                is_quicktest=True,
            )
        _track_quiz_completed(
            data.get('level', 'gcse'),
            data.get('subject', 'physics'),
            data.get('topic', 'forces'),
            score,
            total,
        )
        _note_quiz_finished(
            current_user.id, data.get('level', 'gcse'), data.get('subject', 'physics'), data.get('topic', 'forces'),
            score, total, attempt_id, wrong=_quicktest_wrong_count(problems, answers),
            retry_mode=bool(data.get('retry_mode')), kind='quicktest',
        )
        data['attempt_id'] = attempt_id
        _save_qt(data)

    return attempt_id


def _get_quicktest_session_or_error(session_id):
    viewer_id = current_user.id if current_user.is_authenticated else None
    with get_db() as conn:
        data = load_quicktest_session(conn, session_id)
    if not data:
        return None, _api_error('Quick test session not found', 404, 'not_found')
    if not can_access_quicktest(data, session_id, viewer_id):
        return None, _api_error('Quick test session not accessible', 403, 'forbidden')
    return data, None


def _lesson_quiz_session_summary(data, session_id):
    idx = int(data.get('index', 0))
    total = len(data.get('problems') or [])
    return {
        'session_id': session_id,
        'topic_name': data.get('topic_name'),
        'level': data.get('level'),
        'subject': data.get('subject'),
        'topic': data.get('topic'),
        'lesson_url': data.get('lesson_url'),
        'current': min(idx + 1, total) if total else 0,
        'total': total,
        'finished': idx >= total and total > 0,
        'score': data.get('score'),
        'attempt_id': data.get('attempt_id'),
    }


def _get_lesson_quiz_session_or_error(session_id):
    viewer_id = current_user.id if current_user.is_authenticated else None
    with get_db() as conn:
        data = load_lesson_quiz_session(conn, session_id)
    if not data:
        return None, _api_error('Lesson quiz session not found', 404, 'not_found')
    if not can_access_lesson_quiz(data, session_id, viewer_id):
        return None, _api_error('Lesson quiz session not accessible', 403, 'forbidden')
    return data, None


def _lesson_quiz_user_answer(answers, index):
    if index >= len(answers or []):
        return ''
    value = answers[index]
    if isinstance(value, dict):
        return str(value.get('user_answer') or '')
    return str(value or '')


def _lesson_quiz_score(problems, answers):
    score = 0
    for i, problem in enumerate(problems):
        if grade_lesson_quiz_problem(problem, _lesson_quiz_user_answer(answers, i))['correct']:
            score += 1
    return score


def _finalize_lesson_quiz_session(data, session_id):
    problems = data.get('problems') or []
    answers = list(data.get('answers') or [])
    score = _lesson_quiz_score(problems, answers)
    data['score'] = score
    data['attempt_id'] = None

    if current_user.is_authenticated:
        with get_db() as conn:
            attempt_id = record_quiz_attempt(
                conn,
                current_user.id,
                data['level'],
                data['subject'],
                data['topic'],
                score,
                len(problems),
                answers,
                problems,
                is_retry=bool(data.get('retry_mode')),
            )
        data['attempt_id'] = attempt_id
        _track_quiz_completed(
            data['level'],
            data['subject'],
            data['topic'],
            score,
            len(problems),
        )
        _note_quiz_finished(
            current_user.id, data['level'], data['subject'], data['topic'], score, len(problems), attempt_id,
            wrong=len(problems) - score, retry_mode=bool(data.get('retry_mode')),
        )

    with get_db() as conn:
        save_lesson_quiz_session(conn, session_id, data)
    return score, data.get('attempt_id')


def _apply_lesson_progress_update(
    user_id,
    level,
    subject,
    topic,
    section_key,
    section_label,
    completed_keys=None,
    step_total=None,
):
    with get_db() as conn:
        upsert_lesson_progress(
            conn,
            user_id,
            level,
            subject,
            topic,
            section_key,
            section_label,
            completed_keys=completed_keys,
            step_total=step_total,
        )
        progress = get_lesson_progress(conn, user_id, level, subject, topic)
        settings = get_profile_settings(conn, user_id)

    completed_count = len((progress or {}).get('completed_keys') or [])
    # 2026-11-08 (E10 phase 6): a lesson page saves on load as well as on each step, and that save used to record a
    # lesson-step event (effort points, and so level-ups) every time, so reloading a part-finished lesson farmed points. This
    # was already so before E10 (the event was recorded on every save); the points are now awarded only when the save
    # actually adds a step, and never beyond the lesson's own step total (a client cannot invent steps to farm).
    # The study day is unchanged (one per day, so it cannot be farmed).
    # 2026-11-08 (E10 review fix 5): points follow a ledger of the steps that have earned them (lesson_step_awards), counted against
    # the lesson's own step total from the server (never the client's value; the stored total is only a fallback for a lesson with
    # no known count). Clearing the progress and redoing the lesson, or sending invented keys, earns nothing.
    with get_db() as conn:
        new_steps = award_new_lesson_steps(
            conn, user_id, level, subject, topic,
            (progress or {}).get('completed_keys') or [],
            fallback_total=(progress or {}).get('step_total') or 0,
        )
    if new_steps <= 0:
        if completed_count > 0:
            _record_study_activity(user_id)
        return progress
    visibility = VISIBILITY_FOLLOWERS
    if settings.get('auto_share_lesson'):
        visibility = _normalize_share_visibility(settings.get('default_share_visibility'))
    _record_user_activity(
        user_id,
        ACTIVITY_LESSON_STEP_COMPLETED,
        {
            'level': level,
            'subject': subject,
            'topic': topic,
            'topic_label': _topic_label(level, subject, topic),
            'section_key': section_key,
            'section_label': section_label,
            'completed_count': completed_count,
            'auto_shared': bool(settings.get('auto_share_lesson')),
        },
        visibility,
    )
    if completed_count > 0:
        _record_study_activity(user_id)
    return progress


_TOPIC_LEVEL_ORDER = ('gcse', 'alevel', 'myp', 'eursc')
_TOPIC_SUBJECT_ORDER = {
    'gcse': ('maths', 'physics', 'cs'),
    'alevel': ('physics',),
    'myp': ('chemistry',),
    'eursc': ('science', 'maths', 'maths67'),
}


def _eursc_maths_topic_group(topics):
    """The European School maths group of /topics for the pupil's course: its topics under the course's own year
    (decision M4), then Algebra, Geometry, Statistics and probability; the other course's topics are hidden."""
    view = _maths_course_view('/topics#topics-eursc-maths')
    course = view['current']
    domains = tuple(eursc_maths_syllabus.DOMAINS)
    items = []
    for slug, cfg in iter_topics(topics):
        if course not in cfg.get('courses', ()):
            continue
        year = cfg['placement'][course]
        items.append({
            'slug': slug,
            'name': cfg['name'],
            'level': 'eursc',
            'subject': 'maths',
            'url': f'/topic/eursc/maths/{slug}',
            'order': cfg.get('order'),
            'prereqs': [],
            'year': year,
            'year_label': YEAR_LABELS.get(year, year.upper()),
            'unit_code': '',
            'unit_name': cfg.get('unit_name'),
            'syllabus_ref': None,
        })
    items.sort(key=lambda t: (t['year'], domains.index(topics[t['slug']]['unit_code']), t['order']))
    for position, item in enumerate(items, start=1):
        item['order'] = position          # the path numbers the course's own topics 1, 2, 3 ...
    return {
        'title': f"{LEVEL_LABELS['eursc']} {SUBJECT_LABELS['maths']} ({view['label']})",
        'level': 'eursc',
        'subject': 'maths',
        'topics': items,
        'maths_course': view,
    }


def _eursc_maths67_topic_group(topics):
    """The European School S6-S7 maths group of /topics for the pupil's course: its lessons by year (S6, then S7) in
    syllabus order; the other course's lessons are hidden (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 7)."""
    view = _maths67_course_view('/topics#topics-eursc-maths67')
    course = view['current']
    items = []
    for slug, cfg in iter_topics(topics):
        if course not in cfg.get('courses', ()):
            continue
        year = cfg['placement'][course]
        items.append({
            'slug': slug,
            'name': cfg['name'],
            'level': 'eursc',
            'subject': 'maths67',
            'url': f'/topic/eursc/maths67/{slug}',
            'order': cfg.get('order'),
            'prereqs': [],
            'year': year,
            'year_label': YEAR_LABELS.get(year, year.upper()),
            'unit_code': '',
            'unit_name': cfg.get('unit_name'),
            'syllabus_ref': None,
        })
    items.sort(key=lambda t: (t['year'], t['order']))
    for position, item in enumerate(items, start=1):
        item['order'] = position
    return {
        'title': f"{LEVEL_LABELS['eursc']} {SUBJECT_LABELS['maths67']} S6–S7 ({view['label']})",
        'level': 'eursc',
        'subject': 'maths67',
        'style_subject': 'maths',
        'topics': items,
        'maths_course': view,
    }


def _eursc_ibl_path_topics():
    items = []
    for slug, page in IBL_PAGES.items():
        year = page.get('year')
        items.append({
            'slug': slug,
            'name': page['title'],
            'level': 'eursc',
            'subject': 'science',
            'url': f'/ibl/eursc/science/{slug}',
            'order': page.get('path_order'),
            'prereqs': [],
            'year': year,
            'year_label': YEAR_LABELS.get(year, (year or '').upper()),
            'unit_code': page.get('unit_code'),
            'unit_name': page.get('unit_name'),
            'syllabus_ref': None,
            'is_ibl': True,
        })
    return items


def _build_topic_groups():
    groups = []
    for level in _TOPIC_LEVEL_ORDER:
        subjects = TOPICS.get(level)
        if not subjects:
            continue
        for subject in _TOPIC_SUBJECT_ORDER.get(level, tuple(subjects.keys())):
            topics = subjects.get(subject)
            if topics is None:
                continue
            if _is_eursc_maths(level, subject):
                groups.append(_eursc_maths_topic_group(topics))
                continue
            if _is_eursc_maths67(level, subject):
                groups.append(_eursc_maths67_topic_group(topics))
                continue
            items = [
                {
                    'slug': slug,
                    'name': cfg['name'],
                    'level': level,
                    'subject': subject,
                    'url': f'/topic/{level}/{subject}/{slug}',
                    'order': cfg.get('order'),
                    'prereqs': list(cfg.get('prereqs') or ()),
                    'year': cfg.get('year'),
                    'year_label': YEAR_LABELS.get(cfg.get('year'), (cfg.get('year') or '').upper()),
                    'unit_code': cfg.get('unit_code'),
                    'unit_name': cfg.get('unit_name'),
                    'syllabus_ref': cfg.get('syllabus_ref'),
                }
                for slug, cfg in iter_topics(topics)
            ]
            if level == 'eursc' and subject == 'science':
                items.extend(_eursc_ibl_path_topics())
                items.sort(key=lambda item: (item.get('order') or 0, item.get('slug') or ''))
            groups.append({
                'title': f"{LEVEL_LABELS.get(level, level.title())} {SUBJECT_LABELS.get(subject, subject.title())}",
                'level': level,
                'subject': subject,
                'topics': items,
            })
    return groups


def _coerce_step_total(value):
    if value is None or value == '':
        return None
    try:
        total = int(value)
    except (TypeError, ValueError):
        return None
    if total < 0 or total > 80:
        return None
    return total


def _status_from_progress_entry(entry):
    if isinstance(entry, dict):
        return {
            'mastery': float(entry.get('mastery') or 0),
            'lesson_complete': bool(entry.get('lesson_complete')),
            'ninja': bool(entry.get('ninja')),
            'master_active': bool(entry.get('master_active')),
            'completed_count': int(entry.get('completed_count') or 0),
            'step_total': int(entry.get('step_total') or 0),
        }
    pct = float(entry or 0)
    return {
        'mastery': pct,
        'lesson_complete': pct >= 0.8,
        'ninja': pct >= 0.67,
        'master_active': pct >= 1.0,
        'completed_count': 0,
        'step_total': 0,
    }


def _annotate_topic_path_groups(groups, statuses):
    """Attach lesson-complete / ninja / master flags for the /topics path."""
    statuses = statuses or {}
    for group in groups:
        by_slug = {
            topic['slug']: topic
            for topic in group['topics']
            if not topic.get('is_ibl')
        }
        completed = 0
        ninja_count = 0
        master_count = 0
        for topic in group['topics']:
            if topic.get('is_ibl'):
                topic['mastery'] = 0
                topic['mastery_pct'] = 0
                topic['completed_count'] = 0
                topic['step_total'] = 0
                topic['is_complete'] = False
                topic['is_ninja'] = False
                topic['is_master'] = False
                topic['prereq_hint'] = None
                topic['is_current'] = False
                topic['is_later'] = False
                continue
            key = (topic.get('level'), topic.get('subject'), topic.get('slug'))
            status = _status_from_progress_entry(statuses.get(key))
            topic['mastery'] = status['mastery']
            topic['mastery_pct'] = int(round(status['mastery'] * 100))
            topic['completed_count'] = status['completed_count']
            topic['step_total'] = status['step_total']
            topic['is_complete'] = status['lesson_complete']
            topic['is_ninja'] = status['ninja']
            topic['is_master'] = status['master_active']
            if topic['is_complete']:
                completed += 1
            if topic['is_ninja']:
                ninja_count += 1
            if topic['is_master']:
                master_count += 1
            unmet = []
            for slug in topic.get('prereqs') or []:
                prev = by_slug.get(slug)
                if prev is not None and not prev.get('is_complete'):
                    unmet.append(prev['name'])
            topic['prereq_hint'] = unmet[0] if unmet else None
            topic['is_current'] = False
        current_assigned = False
        for topic in group['topics']:
            if topic.get('is_ibl'):
                continue
            if not topic['is_complete'] and not current_assigned:
                topic['is_current'] = True
                current_assigned = True
            topic['is_later'] = not topic['is_complete'] and not topic['is_current']
        group['completed_count'] = completed
        group['ninja_count'] = ninja_count
        group['master_count'] = master_count
        group['topic_count'] = sum(1 for topic in group['topics'] if not topic.get('is_ibl'))
    return groups


def _generator_topic_options():
    """Topic picker rows in syllabus order, limited to the live launch allowlist."""
    items = []
    for level in _TOPIC_LEVEL_ORDER:
        subjects = TOPICS.get(level) or {}
        for subject in _TOPIC_SUBJECT_ORDER.get(level, tuple(subjects.keys())):
            if not _generator_path_allowed(level, subject):
                continue
            topics = subjects.get(subject) or {}
            course = eursc_maths_course.current_course() if _is_eursc_maths(level, subject) else None
            if _is_eursc_maths67(level, subject):
                course = _request_maths67_course() or eursc_maths67.DEFAULT_COURSE
            for slug, cfg in iter_topics(topics):
                if slug == 'es0_fixture':
                    continue
                if course and course not in cfg.get('courses', ()):
                    continue
                items.append({
                    'slug': slug,
                    'name': cfg.get('name') or slug.replace('_', ' ').title(),
                    'level': level,
                    'subject': subject,
                    'modes': topic_mode_capabilities(level, subject, slug),
                })
    return items


_TOPIC_INDEX = None


def _get_topic_index():
    global _TOPIC_INDEX
    if _TOPIC_INDEX is not None:
        return _TOPIC_INDEX

    items = []
    for level in _TOPIC_LEVEL_ORDER:
        subjects = TOPICS.get(level)
        if not subjects:
            continue
        for subject in _TOPIC_SUBJECT_ORDER.get(level, tuple(subjects.keys())):
            topics = subjects.get(subject)
            if not topics:
                continue
            group = (
                f"{LEVEL_LABELS.get(level, level.title())} "
                f"{SUBJECT_LABELS.get(subject, subject.title())}"
                f"{' S6–S7' if subject == 'maths67' else ''}"
            )
            for slug, cfg in iter_topics(topics):
                items.append({
                    'name': cfg['name'],
                    'slug': slug,
                    'url': f'/topic/{level}/{subject}/{slug}',
                    'group': group,
                })
    _TOPIC_INDEX = items
    return _TOPIC_INDEX


def _search_topics(query, limit=8):
    query = (query or '').strip().lower()
    if len(query) < 2:
        return []

    tokens = query.split()
    matches = []
    seen = set()
    for item in _get_topic_index():
        haystack = ' '.join([
            item['name'].lower(),
            item['slug'].replace('_', ' '),
            item['group'].lower(),
        ])
        if all(token in haystack for token in tokens):
            hit = dict(item)
            hit['via'] = 'title'
            matches.append(hit)
            seen.add(item['url'])

    matches.sort(key=lambda item: (
        0 if item['name'].lower().startswith(query) else 1,
        item['name'].lower(),
    ))

    remaining = max(0, limit - len(matches))
    if remaining > 0:
        with get_db() as conn:
            keyword_hits = search_lesson_keywords(
                conn, query, limit=max(limit * 2, 12)
            )
        for hit in keyword_hits:
            if hit.get('url') in seen:
                continue
            matches.append(hit)
            seen.add(hit['url'])
            remaining -= 1
            if remaining <= 0:
                break
    ranked = matches[:limit]
    for index, item in enumerate(ranked, start=1):
        item['rank'] = index
    return ranked


def _topic_jump_rows(groups):
    """The subject links at the top of /topics: one row per curriculum, its subjects in page order, so the sections
    further down the page are seen (a link scrolls to its section; u4.js)."""
    rows = []
    for group in groups:
        level_label = LEVEL_LABELS.get(group['level'], group['level'].upper())
        title = group['title']
        label = title[len(level_label) + 1:] if title.startswith(level_label + ' ') else title
        if not rows or rows[-1]['level'] != group['level']:
            rows.append({'level': group['level'], 'label': level_label, 'links': []})
        rows[-1]['links'].append({
            'id': f"topics-{group['level']}-{group['subject']}",
            'label': label,
            'subject': group.get('style_subject') or group['subject'],
            'count': group.get('topic_count', len(group['topics'])),
        })
    return rows


@app.route('/topics')
def topics_index():
    groups = _build_topic_groups()
    statuses = {}
    if current_user.is_authenticated:
        with get_db() as conn:
            statuses = topic_status_map(conn, current_user.id)
    _annotate_topic_path_groups(groups, statuses)
    return render_template('topics.html', topic_groups=groups, topic_jump_rows=_topic_jump_rows(groups))


# Sandbox review page for Plan A/B/C auto-grade variants.
_SANDBOX_PLAN_A_ITEMS = (
    {
        'label': 'Python — pick print Hello, World! (MCQ)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'foundational',
        'variant': 'py_found_hello',
        'plan_note': 'Tier 1 MCQ: pick the correct print statement.',
    },
    {
        'label': 'Python — FizzBuzz predict output (MCQ)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'intermediate',
        'variant': 'py_inter_fizzbuzz',
        'plan_note': 'Tier 1 MCQ: predict Fizz / Buzz / FizzBuzz for given i.',
    },
    {
        'label': 'Python — age + 1 (stdin)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'foundational',
        'variant': 'py_found_age',
        'plan_note': 'Tier 2: input + int + print; 2 stdin fixtures.',
    },
    {
        'label': 'Python — Pass/Fail if score (setup)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'foundational',
        'variant': 'py_found_pass',
        'plan_note': 'Tier 2: if/else only; score injected per test via setup.',
    },
    {
        'label': 'Python — Cold / Warm / Hot (stdin branches)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'foundational',
        'variant': 'py_found_elif',
        'plan_note': 'Tier 2: if/elif/else on temperature input.',
    },
    {
        'label': 'Python — countdown 10→1 + Blast off! (fixed output)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'foundational',
        'variant': 'py_found_countdown',
        'plan_note': 'Tier 2: while loop; no stdin, multi-line stdout.',
    },
    {
        'label': 'Python — Hello, First Last! (two stdin lines)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'foundational',
        'variant': 'py_found_string_concat',
        'plan_note': 'Tier 2: two input() calls and string greeting.',
    },
    {
        'label': 'Python — password until secure (stdin loop)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'intermediate',
        'variant': 'py_inter_password',
        'plan_note': 'Tier 2: while loop with repeated input().',
    },
    {
        'label': 'Python — is_even(42) (function + print)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'intermediate',
        'variant': 'py_inter_is_even',
        'plan_note': 'Tier 2: define function; fixed True output.',
    },
    {
        'label': 'Python — palindrome tests (function, two prints)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'intermediate',
        'variant': 'py_inter_palindrome',
        'plan_note': 'Tier 2: two boolean results on separate lines.',
    },
    {
        'label': 'Python — to_binary(42) (difficult function)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'difficult',
        'variant': 'py_diff_binary',
        'plan_note': 'Tier 2: algorithm function; expected 101010.',
    },
    {
        'label': 'Python — Caesar cipher (difficult function)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'difficult',
        'variant': 'py_diff_caesar',
        'plan_note': 'Tier 2: string algorithm; print shifted text.',
    },
    {
        'label': 'Python — divide-by-zero handling (stdin + exceptions)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'difficult',
        'variant': 'py_diff_exception_handling',
        'plan_note': 'Tier 2: try/except; Invalid input and divide-by-zero.',
    },
    {
        'label': 'Python — name, age, height (flexible output)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'foundational',
        'variant': 'py_found_variables',
        'plan_note': 'Tier 3: validate name + int + float on one line.',
    },
    {
        'label': 'Python — numbered file lines (mock open)',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'difficult',
        'variant': 'py_diff_file',
        'plan_note': 'Tier 3: virtual files; numbered lines or File not found.',
    },
    {
        'label': 'Python — highest & average from scores.txt',
        'topic': 'python_programming',
        'subject': 'cs',
        'difficulty': 'difficult',
        'variant': 'py_diff_read_scores_file',
        'plan_note': 'Tier 3: virtual scores.txt; max and mean to 1 d.p.',
    },
)


@app.get('/sandbox/plan-a-checkpoints')
def sandbox_plan_a_checkpoints():
    """Sandbox-only quiz for Plan A auto-grade variants. Not linked from navigation."""
    try:
        index = int(request.args.get('q', 0))
    except (TypeError, ValueError):
        index = 0
    n = len(_SANDBOX_PLAN_A_ITEMS)
    index = max(0, min(index, n - 1))

    items = []
    for i, spec in enumerate(_SANDBOX_PLAN_A_ITEMS):
        subject = spec.get('subject', 'maths')
        topic_config = TOPICS['gcse'][subject][spec['topic']]
        entry = {
            **spec,
            'subject': subject,
            'topic_name': topic_config.get('name', spec['topic']),
            'problem': None,
        }
        if i == index:
            problem = topic_config['func'](
                spec['difficulty'],
                'practice',
                variant_name=spec['variant'],
            )
            problem['variant_name'] = spec['variant']
            entry['problem'] = problem
            _sync_last_problem_payload(
                problem,
                level='gcse',
                subject=subject,
                topic=spec['topic'],
                mode='practice',
                difficulty=spec['difficulty'],
            )
        items.append(entry)

    return render_template(
        'sandbox_plan_a.html',
        items=items,
        index=index,
    )


def _guide_preview_enabled():
    """Dev-only preview pages — localhost always; else PB_STYLEGUIDE / PB_TESTING."""
    if os.environ.get('PB_STYLEGUIDE') == '1' or os.environ.get('PB_TESTING') == '1':
        return True
    host = (request.host or '').split(':', 1)[0].lower()
    if host in ('127.0.0.1', 'localhost', '[::1]'):
        return True
    site = (os.environ.get('SITE_URL') or '').strip()
    return not site.startswith('https://')


@app.get('/styleguide')
def styleguide():
    """Component gallery for the Phase U redesign (docs/UI_REDESIGN.md U0.11).

    Dev-only: available on localhost; elsewhere set PB_STYLEGUIDE=1 (or PB_TESTING=1).
 404 on production HTTPS.
    """
    if not _guide_preview_enabled():
        abort(404)
    return render_template('styleguide.html', zorp_motion_demo=True)


@app.get('/guide-preview')
def guide_preview():
    """E6 / A1 — preview origin overlay without logging in. Dev-only."""
    if not _guide_preview_enabled():
        abort(404)
    # E10 phase 4: one real badge per family for the badge stage buttons (the same display data a page would carry)
    samples = {
        'streak': 'streak_7', 'daily': 'qotd_7', 'practice': 'questions_25', 'explorer': 'topics_10',
        'learning': 'first_lesson_step', 'topic_completed': 'topic_completed:gcse:maths:algebra',
        'topic_ninja': 'topic_ninja:gcse:maths:algebra', 'topic_master': 'topic_master:gcse:maths:algebra',
        'subject': 'subject_completed:gcse:maths', 'accuracy': 'accuracy_top_friend',
    }
    preview_badges = {name: _badge_payload(key) for name, key in samples.items()}
    return render_template('guide_preview.html', guide_preview_mode=True, preview_badges=preview_badges)


@app.get('/celebrations-gallery')
def celebrations_gallery():
    """Dev-only (as /guide-preview): every badge and every celebration in one place, each playable on the real stage, cards and
    reactions. The page runs in preview mode (data-guide-preview), so nothing it plays is saved to an account, and it never takes
    the signed-in pupil's own waiting celebrations (see inject_nav). Rows follow the Milestones shelf (models/badge_shelf.py)."""
    if not _guide_preview_enabled():
        abort(404)
    # the wardrobe line a badge would carry: an item named by its badge, else the first badge of a family opens that family's item
    item_for = {}
    for item in zorp_wardrobe.ITEMS:
        rule = item.get('unlock')
        if not rule:
            continue
        if rule[0] == 'badge':
            item_for.setdefault(rule[1], item)
        else:
            first = next((k for k, m in MILESTONE_CATALOG.items() if (m.get('family') or '') == rule[1]), None)
            if first:
                item_for.setdefault(first, item)

    from models.gamification import _pose_from_meta, milestone_meta

    def payload(key):
        info = badge_display(key)
        out = {name: info[name] for name in BADGE_STAGE_FIELDS}
        out['how'] = info['how']
        out['pose'] = _pose_from_meta(milestone_meta(key))   # the medallion face (a Zorp pose for some badges)
        item = item_for.get(key)
        if item:
            out['wardrobe'] = {'id': item['id'], 'name': item['name'], 'noun': item['noun']}
        return out

    rows = [{'title': title, 'badges': [payload(k) for k in keys]} for _id, title, keys in badge_shelf.LINES + (badge_shelf.EXTRAS,)]
    rows.append({'title': 'A subject (GCSE Maths)', 'badges': [payload(f'subject_{k}:gcse:maths') for k in ('completed', 'ninja', 'master')]})
    rows.append({'title': 'A topic (Order of Operations)', 'badges': [payload(f'topic_{k}:gcse:maths:bidmas') for k in ('completed', 'ninja', 'master')]})
    others = [k for k in MILESTONE_CATALOG if k.startswith('subject_') and ':gcse:maths' not in k]
    path_sample = {'label': progress_bits.LABELS['path'], 'done': progress_bits.LABELS['done'], 'steps': [
        {'id': k, 'label': label, 'done': i < 2} for i, (k, label) in enumerate(progress_bits.STEPS)]}
    return render_template(
        'celebrations_gallery.html', guide_preview_mode=True, gallery_rows=rows, gallery_other_subjects=len(others),
        gallery_count=len(MILESTONE_CATALOG), gallery_next=progress_bits.NEXT, gallery_labels=progress_bits.LABELS,
        gallery_path=path_sample, gallery_bar=progress_bits.BAR_DONE + ' ' + progress_bits.NEXT['ninja'],
    )


@app.route('/about')
def about():
    return render_template('about.html')


def _legal_context():
    ico = ico_registration_number()
    return {
        'controller_name': controller_name(),
        'privacy_contact_email': privacy_contact_email(),
        'ico_registration_number': ico or 'Not yet registered — required before public launch',
    }


@app.route('/privacy')
def legal_privacy():
    return render_template('legal_privacy.html', **_legal_context())


@app.route('/privacy/simple')
def legal_privacy_simple():
    return render_template('legal_privacy_simple.html', **_legal_context())


@app.route('/terms')
def legal_terms():
    return render_template('legal_terms.html', **_legal_context())


def _static_pin(template, script):
    """The ?v= pin a template puts on a static script, as 'v<N>' ('' when it cannot be read)."""
    try:
        text = (Path(app.root_path) / 'templates' / template).read_text(encoding='utf-8')
    except OSError:
        return ''
    m = re.search(r'filename=[\'\"]js/' + re.escape(script) + r'[\'\"]\s*\)\s*\}\}\?v=(\d+)', text)
    return f'v{m.group(1)}' if m else ''


@app.get('/api/v1/build-info')
def api_v1_build_info():
    return jsonify({
        'ok': True,
        'buddy_embed': 'v6',
        'study_buddy_js': _static_pin('base.html', 'study-buddy.js'),   # read from base.html: it cannot go stale
        'theme_settings': True,
        'guide_preview': '/guide-preview',
        'repo_root': str(_ROOT),
        'db_path': _db_path(),
        'pb_testing': os.environ.get('PB_TESTING') == '1',
    })


@app.get('/offline')
def offline():
    return render_template('offline.html')


@app.get('/sw.js')
def service_worker():
    """Serve the service worker from the site root so it can control the whole origin."""
    path = _ROOT / 'static' / 'js' / 'sw.js'
    response = Response(path.read_text(encoding='utf-8'), mimetype='application/javascript')
    response.headers['Service-Worker-Allowed'] = '/'
    response.headers['Cache-Control'] = 'no-cache'
    return response


@app.get('/manifest.webmanifest')
def web_manifest():
    manifest_path = _ROOT / 'static' / 'manifest.webmanifest'
    with manifest_path.open(encoding='utf-8') as handle:
        data = json.load(handle)
    theme = normalize_theme_preference(request.cookies.get('pb_theme', THEME_SYSTEM))
    if theme == 'dark':
        data['background_color'] = '#0f1724'
        data['theme_color'] = '#0f1724'
    elif theme == 'light':
        data['background_color'] = '#f2f6fa'
        data['theme_color'] = '#1a86d4'
    else:
        prefers_dark = request.headers.get('Sec-CH-Prefers-Color-Scheme') == 'dark'
        if prefers_dark:
            data['background_color'] = '#0f1724'
            data['theme_color'] = '#0f1724'
    response = jsonify(data)
    response.mimetype = 'application/manifest+json'
    return response


@app.get('/favicon.ico')
def favicon_ico():
    return send_from_directory(
        _ROOT / 'static' / 'icons',
        'favicon.ico',
        mimetype='image/x-icon',
    )


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))

    errors = {}
    form = {
        'email': '',
        'handle': '',
    }

    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            errors['form'] = 'Your session expired. Please try again.'
        else:
            allowed, _rem = _auth_rate_limit('register', 10)
            if not allowed:
                errors['form'] = 'Too many registration attempts. Try again tomorrow.'
            form['email'] = request.form.get('email', '')
            form['handle'] = request.form.get('handle', '')
            password = request.form.get('password', '')
            confirm = request.form.get('confirm_password', '')
            age_ok = request.form.get('age_confirm') == '1'

            for field, validator, value in (
                ('email', validate_email, form['email']),
                ('handle', validate_handle, form['handle']),
                ('password', validate_password, password),
            ):
                msg = validator(value)
                if msg:
                    errors[field] = msg

            if not age_ok:
                errors['age_confirm'] = 'You must confirm you are 13 or older to create an account.'

            if password and confirm and password != confirm:
                errors['confirm_password'] = 'Passwords do not match.'

            if not errors:
                email = normalize_email(form['email'])
                handle = normalize_handle(form['handle'])
                with get_db() as conn:
                    reserved_msg = validate_handle(handle, conn)
                    if reserved_msg:
                        errors['handle'] = reserved_msg
                    elif User.get_by_email(conn, email) or User.get_by_handle(conn, handle):
                        # Same message for email/handle conflicts (no account enumeration).
                        errors['form'] = (
                            'Could not create that account. '
                            'Try a different email or handle.'
                        )
                    else:
                        user = User.create(conn, email, handle, password)
                        ensure_user_profile(conn, user.id)
                        apply_new_account_defaults(conn, user.id)   # E10: sounds on for a new account
                        raw = create_email_verification_token(conn, user.id)
                        _send_verify_email(user, raw)
                        login_user(user, remember=True)
                        user.touch_login(conn)
                        # E7 Phase 3: flash into whichever page this redirect actually
                        # lands on, so a new pupil sees the confirm-your-email notice
                        # right away instead of on their next, unrelated /profile visit.
                        if not get_profile_settings(conn, user.id)['welcome']['done']:
                            flash_for(
                                'welcome',
                                'Welcome to Problem Bank! Check your email to confirm your address.',
                                'success',
                            )
                            return redirect(url_for('welcome'))
                        flash_for(
                            'profile',
                            'Welcome to Problem Bank! Check your email to confirm your address.',
                            'success',
                        )
                        return redirect(url_for('profile'))

    return render_template('register.html', errors=errors, form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))

    error = None
    email_value = ''

    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            error = 'Your session expired. Please try again.'
        else:
            allowed, _rem = _auth_rate_limit('login', 30)
            if not allowed:
                error = 'Too many login attempts. Try again tomorrow.'
            else:
                email_value = request.form.get('email', '')
                password = request.form.get('password', '')
                remember = request.form.get('remember') == '1'

                if not normalize_email(email_value):
                    error = 'Email is required.'
                elif not password:
                    error = 'Password is required.'
                else:
                    from werkzeug.security import check_password_hash
                    dummy_hash = (
                        'scrypt:32768:8:1$dummy$0123456789abcdef0123456789abcdef'
                        '0123456789abcdef0123456789abcdef'
                    )
                    with get_db() as conn:
                        user = User.get_by_email(conn, normalize_email(email_value))
                        if user and is_bot_user(user):
                            check_password_hash(dummy_hash, password or 'x')
                            error = 'Invalid email or password.'
                        elif user and is_login_locked(conn, user.id):
                            check_password_hash(dummy_hash, password or 'x')
                            error = 'Invalid email or password.'
                        elif user and user.is_active and user.check_password(password):
                            clear_login_failures(conn, user.id)
                            login_user(user, remember=remember)
                            user.touch_login(conn)
                            return redirect(_safe_redirect_target(request.args.get('next')))
                        else:
                            if user and not is_bot_user(user):
                                record_login_failure(conn, user.id)
                            check_password_hash(dummy_hash, password or 'x')
                            error = 'Invalid email or password.'

    return render_template('login.html', error=error, email_value=email_value)


@app.post('/logout')
def logout():
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('index', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('index'))
    logout_user()
    flash_for('index', 'You have been logged out.', 'success')
    return redirect(url_for('index'))


FORGOT_PASSWORD_DAILY_LIMIT = 5
EXPORT_DAILY_LIMIT = 2
GENERIC_RESET_NOTICE = 'If that email is on an account, we sent a reset link.'


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))
    notice = None
    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            notice = 'Your session expired. Please try again.'
        else:
            allowed, _rem = _auth_rate_limit('forgot_password', FORGOT_PASSWORD_DAILY_LIMIT)
            if not allowed:
                notice = 'Too many reset requests. Try again tomorrow.'
            else:
                email = normalize_email(request.form.get('email', ''))
                if email:
                    with get_db() as conn:
                        user = User.get_by_email(conn, email)
                        if user and user.is_active and not is_bot_user(user):
                            raw = create_password_reset_token(conn, user.id)
                            _send_reset_email(user, raw)
                notice = GENERIC_RESET_NOTICE
    return render_template('forgot_password.html', notice=notice)


@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('profile'))
    error = None
    with get_db() as conn:
        valid = peek_password_reset_token(conn, token)
    if request.method == 'GET' and not valid:
        return render_template('reset_password.html', token=token, error='This reset link is invalid or has expired.', invalid=True)

    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            error = 'Your session expired. Please try again.'
        else:
            allowed, _rem = _auth_rate_limit('reset_password', FORGOT_PASSWORD_DAILY_LIMIT)
            if not allowed:
                error = 'Too many reset attempts. Try again tomorrow.'
            else:
                password = request.form.get('password', '')
                confirm = request.form.get('confirm_password', '')
                msg = validate_password(password)
                if msg:
                    error = msg
                elif password != confirm:
                    error = 'Passwords do not match.'
                else:
                    with get_db() as conn:
                        user_id = consume_password_reset_token(conn, token)
                        if not user_id:
                            error = 'This reset link is invalid or has expired.'
                        else:
                            user = User.get_by_id(conn, user_id)
                            if not user:
                                error = 'This reset link is invalid or has expired.'
                            else:
                                user.set_password(conn, password)
                                flash_for('login', 'Password updated. You can log in now.', 'success')
                                return redirect(url_for('login'))
    return render_template('reset_password.html', token=token, error=error, invalid=False)


@app.route('/verify-email/<token>')
def verify_email(token):
    with get_db() as conn:
        user_id = consume_email_verification_token(conn, token)
    if user_id:
        flash_for('profile', 'Your email is confirmed.', 'success')
        if current_user.is_authenticated:
            with get_db() as conn:
                refreshed = User.get_by_id(conn, current_user.id)
            if refreshed:
                login_user(refreshed, remember=True)
            return redirect(url_for('profile'))
        return redirect(url_for('login'))
    flash_for('login', 'That confirmation link is invalid or has expired.', 'error')
    return redirect(url_for('login'))


def _shelf_links(conn, user_id, settings, welcome_track=None):
    """E11 Phase 3: where each Next up link goes. The pupil's own topic is the one practised or read most recently, else the one
    chosen at welcome; with none, the links open the topic list."""
    topic = None
    for sql in ('SELECT level, subject, topic FROM generator_mcq_attempts WHERE user_id = ? ORDER BY created_at DESC, id DESC LIMIT 1',
                'SELECT level, subject, topic FROM lesson_progress WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1'):
        row = conn.execute(sql, (user_id,)).fetchone()
        if row and _lesson_render_spec(row['level'], row['subject'], row['topic']):
            topic = (row['level'], row['subject'], row['topic'])
            break
    chosen = (settings.get('welcome') or {}).get('topic')
    if topic is None and welcome_track and chosen and _lesson_render_spec(welcome_track['level'], welcome_track['subject'], chosen):
        topic = (welcome_track['level'], welcome_track['subject'], chosen)
    every = url_for('topics_index')
    links = {'topics': every, 'study': every, 'lesson': every, 'quiz': every, 'practice': url_for('index'),
             'daily': url_for('qotd_page'), 'classwork': url_for('student_class_work'), 'tour': url_for('profile_settings')}
    if topic:
        level, subject, slug = topic
        links['lesson'] = links['study'] = url_for('topic_page', level=level, subject=subject, topic=slug)
        links['practice'] = url_for('index', level=level, subject=subject, topic=slug)
        if _lesson_quiz_available(level, subject, slug):
            links['quiz'] = url_for('lesson_mcq_quiz', level=level, subject=subject, topic=slug)
    return links


@app.route('/profile')
@login_required
def profile():
    with get_db() as conn:
        ensure_user_profile(conn, current_user.id)
        saved = list_saved_problems(conn, current_user.id, limit=10)
        progress = list_lesson_progress(conn, current_user.id, limit=10)
        quizzes = list_quiz_attempts(conn, current_user.id, limit=10)
        mcq_attempts = list_generator_mcq_attempts_for_display(conn, current_user.id, limit=10)
        practice_streak = get_practice_streak(conn, current_user.id)
        study_streak = get_study_streak(conn, current_user.id)
        streak_dots = streak_week_dots(conn, current_user.id)
        streak_calendar_rows = streak_calendar(conn, current_user.id, weeks=4)
        weekly_effort_days = weekly_effort_by_day(conn, current_user.id)
        accuracy_trend = recent_accuracy_trend(conn, current_user.id, limit=10)
        streak_ring = streak_ring_progress(study_streak.get('current'))
        today_card = progress_bits.today(conn, current_user.id, study_streak)   # E11 Phase 4 (plan 4.4): the Today row
        weekly_recap = get_weekly_recap(conn, current_user.id)
        leaderboard = friend_effort_leaderboard(conn, current_user.id, days=7)
        pending_suggestions = count_pending_suggestions(conn, current_user.id)
        challenges = list_challenges_for_user(conn, current_user.id, limit=10)
        study_pair = get_active_study_pair(conn, current_user.id)
        study_pair_invites = list_pending_study_pair_invites(conn, current_user.id)
        buddy_recap = buddy_weekly_recap(conn, current_user.id)
        weak_topics = _weak_topics_for_user(conn, current_user.id, limit=8)
        due_today = _revision_queue_for_user(conn, current_user.id)
        skill_gaps = _skill_gaps_for_user(conn, current_user.id, limit=6)
        own_settings = get_profile_settings(conn, current_user.id)
        avatar = own_settings.get('avatar')
        # E10 phase 6b: Zorp's wardrobe panel (?try=<item id> puts an unlocked item on in the preview, unsaved)
        wardrobe = zorp_wardrobe.page_model(
            conn, current_user.id, own_settings.get('zorp_outfit_json'), (request.args.get('try') or '')[:40]
        )
        reflection_type = (request.args.get('reflection_type') or '').strip().lower() or None
        if reflection_type and reflection_type not in REFLECTION_PROMPT_TYPES:
            reflection_type = None
        reflections = list_reflections(
            conn,
            current_user.id,
            limit=12,
            prompt_type=reflection_type,
        )
        revision_plan = _revision_plan_for_user(conn, current_user.id)
        mastery_map = topic_mastery_map(conn, current_user.id)
        mastery_topics = []
        for (level, subject, topic), pct in sorted(
            mastery_map.items(),
            key=lambda item: (-item[1], item[0][0], item[0][1], item[0][2]),
        ):
            if pct <= 0:
                continue
            mastery_topics.append({
                'level': level,
                'subject': subject,
                'topic': topic,
                'topic_label': _topic_label(level, subject, topic),
                'topic_url': url_for(
                    'topic_page',
                    level=level,
                    subject=subject,
                    topic=topic,
                ),
                'mastery_pct': int(round(pct * 100)),
            })
            if len(mastery_topics) >= 12:
                break
        # E11 Phase 3 (docs/BADGES_AND_CELEBRATIONS_PLAN.md 4.1): the shelf by line, Next up by progress, own subjects first.
        # E10 phase 7's "New" ribbon (the last 7 days) is set by badge_shelf.build.
        welcome_track = _welcome_track((own_settings.get('welcome') or {}).get('level'))
        own_pairs = {(welcome_track['level'], welcome_track['subject'])} if welcome_track else set()
        shelf = badge_shelf.build(conn, current_user.id, own=own_pairs)
        shelf_links = _shelf_links(conn, current_user.id, own_settings, welcome_track)
        badges_earned = shelf['earned_count']
        # E10 phase 8: Zorp's story shelf (which chapters the earned badges open; watched flags are in the guide state)
        story_shelf = zorp_story.shelf(shelf['earned_keys'], own_settings.get('guide'))
    for item in saved:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])
    for item in progress:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])
        item['lesson_url'] = url_for(
            'topic_page',
            level=item['level'],
            subject=item['subject'],
            topic=item['topic'],
        )
    for item in quizzes:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])
    for item in mcq_attempts:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])
        item['correct'] = bool(item.get('correct'))
        if item.get('is_multipart') or item.get('score_total'):
            item['score'] = int(item.get('score') or 0)
            item['total'] = int(item.get('total') or item.get('score_total') or 0)
    if weekly_recap.get('best_quiz'):
        bq = weekly_recap['best_quiz']
        bq['topic_label'] = _topic_label(bq['level'], bq['subject'], bq['topic'])
    for item in leaderboard:
        item['profile_url'] = url_for('public_profile', handle=item['handle'])
    for item in challenges:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])
        item['summary'] = serialize_challenge(item, current_user.id)
    reflection_rows = [
        _serialize_reflection(item, external_urls=False) for item in reflections
    ]
    pending_challenges = sum(
        1 for c in challenges
        if c['status'] == CHALLENGE_PENDING
        and not user_has_submitted(c, current_user.id)
    )
    return render_template(
        'profile.html',
        saved_problems=saved,
        lesson_progress=progress,
        quiz_attempts=quizzes,
        mcq_attempts=mcq_attempts,
        practice_streak=practice_streak,
        study_streak=study_streak,
        streak_dots=streak_dots,
        streak_calendar_rows=streak_calendar_rows,
        weekly_effort_days=weekly_effort_days,
        accuracy_trend=accuracy_trend,
        streak_ring=streak_ring,
        shelf=shelf,
        shelf_links=shelf_links,
        today_card=today_card,
        progress_labels=progress_bits.LABELS,
        story_shelf=story_shelf,
        weekly_recap=weekly_recap,
        friend_leaderboard=leaderboard[:5],
        pending_suggestions=pending_suggestions,
        challenges=challenges,
        pending_challenges=pending_challenges,
        study_pair=study_pair,
        study_pair_invites=study_pair_invites,
        buddy_recap=buddy_recap,
        weak_topics=weak_topics,
        due_today=due_today,
        skill_gaps=skill_gaps,
        reflections=reflection_rows,
        reflection_type_filter=reflection_type,
        reflection_prompt_types=sorted(PROMPT_TYPE_LABELS.items()),
        revision_plan=revision_plan,
        revision_plan_levels=_revision_plan_levels(),
        revision_plan_subjects=_revision_plan_scope_options(),
        public_profile_url=_public_profile_url(current_user.handle),
        avatar=avatar or dict(DEFAULT_AVATAR),
        wardrobe=wardrobe,
        mastery_topics=mastery_topics,
        badges_earned=badges_earned,
    )


@app.post('/profile/revision-plan')
@login_required
def profile_revision_plan_save():
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('profile', 'Session expired — try again.', 'error')
        return redirect(url_for('profile'))

    if request.form.get('action') == 'clear':
        with get_db() as conn:
            delete_revision_plan_settings(conn, current_user.id)
        flash_for('profile', 'Exam revision plan cleared.', 'success')
        return redirect(url_for('profile'))

    level = (request.form.get('level') or '').strip()
    subject = (request.form.get('subject') or '').strip()
    exam_date = (request.form.get('exam_date') or '').strip()
    try:
        TOPICS[level][subject]
    except KeyError:
        flash_for('profile', 'Choose a valid level and subject.', 'error')
        return redirect(url_for('profile'))
    try:
        with get_db() as conn:
            upsert_revision_plan_settings(
                conn,
                current_user.id,
                level,
                subject,
                exam_date,
            )
    except ValueError as exc:
        code = str(exc)
        if code == 'exam_date_past':
            flash_for('profile', 'Exam date must be today or in the future.', 'error')
        elif code == 'exam_date_too_far':
            flash_for('profile', f'Exam date must be within {MAX_EXAM_LEAD_DAYS} days.', 'error')
        elif code == 'invalid_exam_date':
            flash_for('profile', 'Enter a valid exam date.', 'error')
        else:
            flash_for('profile', 'Could not save revision plan — check your inputs.', 'error')
        return redirect(url_for('profile'))

    flash_for('profile', 'Exam revision plan updated.', 'success')
    return redirect(url_for('profile'))


def _class_value_error_api(exc):
    code = str(exc)
    messages = {
        'teacher_required': ('Enable teacher mode first', 403, 'teacher_required'),
        'name_required': ('Class name is required', 400, 'missing_fields'),
        'name_too_long': (f'Class name must be {CLASS_NAME_MAX} characters or fewer', 400, 'invalid_field'),
        'level_subject_pair': ('level and subject must be set together', 400, 'invalid_field'),
        'invalid_topic': ('Invalid level or subject', 400, 'invalid_topic'),
        'class_limit': ('Too many active classes', 400, 'class_limit'),
        'not_found': ('Class not found', 404, 'not_found'),
        'class_archived': ('This class is archived', 400, 'class_archived'),
        'join_disclosure_required': (
            'Confirm the join disclosure before joining',
            400,
            'join_disclosure_required',
        ),
        'invalid_join_code': ('That join code is not valid', 404, 'invalid_join_code'),
        'self_join': ('You cannot join a class you teach', 400, 'self_join'),
        'already_member': ('You are already in this class', 409, 'already_member'),
        'class_full': ('This class is full', 400, 'class_full'),
        'invalid_count': (
            f'Choose between {MIN_ASSIGNMENT_QUESTIONS} and {MAX_ASSIGNMENT_QUESTIONS} questions',
            400,
            'invalid_count',
        ),
        'invalid_difficulty': ('Invalid difficulty', 400, 'invalid_difficulty'),
        'generate_failed': ('Could not generate those questions', 400, 'generate_failed'),
        'no_recipients': ('Choose at least one student, or all active members', 400, 'no_recipients'),
        'not_in_class': ('That student is not an active member of this class', 400, 'not_in_class'),
        'invalid_student': ('Invalid student id', 400, 'invalid_field'),
        'assignment_limit': ('Too many assignments for this class', 400, 'assignment_limit'),
        'missing_answer': ('An answer is required', 400, 'missing_fields'),
        'answer_too_long': ('That answer is too long', 400, 'answer_too_long'),
        'already_answered': ('That question is already answered', 400, 'already_answered'),
        'already_complete': ('This set is already complete', 400, 'already_complete'),
        'invalid_index': ('Invalid question index', 400, 'invalid_index'),
        'not_gradable': ('That question cannot be graded', 400, 'not_gradable'),
        'user_not_found': ('That handle was not found', 404, 'user_not_found'),
        'self_invite': ('You cannot invite yourself', 400, 'self_invite'),
        'already_invited': ('That student already has a pending invite', 409, 'already_invited'),
        'invite_not_pending': ('That invite is no longer pending', 409, 'invite_not_pending'),
        'invite_limit': ('Too many pending invites for this class', 400, 'invite_limit'),
        'blocked': ('You cannot join or invite this user', 403, 'blocked'),
    }
    message, status, err_code = messages.get(code, (code, 400, 'invalid_request'))
    return _api_error(message, status, err_code)


def _class_value_error_flash(exc):
    code = str(exc)
    messages = {
        'teacher_required': 'Enable teacher mode first.',
        'name_required': 'Give the class a name.',
        'name_too_long': 'That class name is too long.',
        'level_subject_pair': 'Choose both a level and a subject, or leave both blank.',
        'invalid_topic': 'Choose a valid level and subject.',
        'class_limit': 'You already have as many active classes as allowed.',
        'not_found': 'That class was not found.',
        'class_archived': 'This class is archived.',
        'join_disclosure_required': 'Tick the box to confirm you have read what joining means.',
        'invalid_join_code': 'That join code is not valid.',
        'self_join': 'You cannot join a class you teach.',
        'already_member': 'You are already in this class.',
        'class_full': 'This class is full (40 students).',
        'invalid_count': f'Choose between {MIN_ASSIGNMENT_QUESTIONS} and {MAX_ASSIGNMENT_QUESTIONS} questions.',
        'invalid_difficulty': 'Choose a valid difficulty.',
        'generate_failed': 'Could not generate those questions. Try another topic.',
        'no_recipients': 'Choose at least one student, or all active members.',
        'not_in_class': 'That student is not an active member of this class.',
        'invalid_student': 'Choose students from the roster.',
        'assignment_limit': 'This class already has as many assignments as allowed.',
        'missing_answer': 'Enter an answer first.',
        'answer_too_long': 'That answer is too long.',
        'already_answered': 'You have already answered that question.',
        'already_complete': 'This set is already complete.',
        'invalid_index': 'That question is not in this set.',
        'not_gradable': 'That question cannot be graded.',
        'user_not_found': 'That handle was not found.',
        'self_invite': 'You cannot invite yourself.',
        'already_invited': 'That student already has a pending invite.',
        'invite_not_pending': 'That invite is no longer pending.',
        'invite_limit': 'This class already has as many pending invites as allowed.',
        'blocked': 'You cannot join or invite this user.',
    }
    return messages.get(code, 'Could not update the class.')


def _json_flag(payload, key):
    value = payload.get(key) if isinstance(payload, dict) else None
    if value is True or value == 1:
        return True
    if isinstance(value, str) and value.strip().lower() in ('1', 'true', 'yes', 'on'):
        return True
    return False


def _class_csv_response(filename, body):
    return Response(
        body,
        mimetype='text/csv; charset=utf-8',
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"',
            'X-Content-Type-Options': 'nosniff',
        },
    )


def _invite_target_user(conn, handle):
    target = get_user_by_handle(conn, normalize_handle(handle))
    if not target or not target.is_active or is_bot_user(target):
        raise ValueError('user_not_found')
    return target


def _assignment_student_ids(payload):
    raw = payload.get('student_ids') if isinstance(payload, dict) else None
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValueError('invalid_student')
    return raw


def _teacher_create_assignment(conn, teacher_id, class_id, payload):
    preview_id = payload.get('preview_id')
    if preview_id not in (None, ''):
        try:
            preview_id = int(preview_id)
        except (TypeError, ValueError):
            raise ValueError('not_found')
        assign_all = _json_flag(payload, 'all')
        student_ids = resolve_recipients(
            conn,
            teacher_id,
            class_id,
            assign_all=assign_all,
            student_ids=_assignment_student_ids(payload),
        )
        preview = consume_preview(conn, teacher_id, class_id, preview_id)
        return create_assignment(
            conn,
            teacher_id,
            class_id,
            level=preview['level'],
            subject=preview['subject'],
            topic=preview['topic'],
            mode=preview['mode'],
            difficulty=preview['difficulty'],
            problems=preview['problems'],
            student_ids=student_ids,
        )
    level, subject, topic, difficulty, mode, count = _parse_assignment_scope(payload)
    problems, mode = _freeze_class_work_problems(
        level, subject, topic, mode, difficulty, count, course=payload.get('course'),
    )
    assign_all = _json_flag(payload, 'all')
    student_ids = resolve_recipients(
        conn,
        teacher_id,
        class_id,
        assign_all=assign_all,
        student_ids=_assignment_student_ids(payload),
    )
    return create_assignment(
        conn,
        teacher_id,
        class_id,
        level=level,
        subject=subject,
        topic=topic,
        mode=mode,
        difficulty=difficulty,
        problems=problems,
        student_ids=student_ids,
    )


def _teacher_preview_assignment(conn, teacher_id, class_id, payload):
    level, subject, topic, difficulty, mode, count = _parse_assignment_scope(payload)
    problems, mode = _freeze_class_work_problems(
        level, subject, topic, mode, difficulty, count, course=payload.get('course'),
    )
    return save_preview(
        conn,
        teacher_id,
        class_id,
        level=level,
        subject=subject,
        topic=topic,
        mode=mode,
        difficulty=difficulty,
        problems=problems,
    )


@app.route('/teacher/classes', methods=['GET', 'POST'])
@login_required
def teacher_classes():
    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            flash_for('teacher_classes', 'Session expired — try again.', 'error')
            return redirect(url_for('teacher_classes'))
        action = (request.form.get('action') or '').strip()
        if action == 'enable':
            with get_db() as conn:
                enable_teacher(conn, current_user.id)
            flash_for('teacher_classes', 'Teacher tools are on. You still use this account to study.', 'success')
            return redirect(url_for('teacher_classes'))
        if action == 'create':
            scope = (request.form.get('scope') or '').strip()
            level = ''
            subject = ''
            if scope:
                if ':' not in scope:
                    flash_for('teacher_classes', 'Choose a valid level and subject.', 'error')
                    return redirect(url_for('teacher_classes'))
                level, subject = scope.split(':', 1)
            try:
                with get_db() as conn:
                    created = create_class(
                        conn,
                        current_user.id,
                        request.form.get('name'),
                        level,
                        subject,
                    )
            except ValueError as exc:
                flash_for('teacher_classes', _class_value_error_flash(exc), 'error')
                return redirect(url_for('teacher_classes'))
            flash_for(
                'teacher_classes',
                f'Class created. Join code {created["join_code"]}. Students join after reading the disclosure — only you can remove them.',
                'success',
            )
            return redirect(url_for('teacher_classes'))
        flash_for('teacher_classes', 'Unknown action.', 'error')
        return redirect(url_for('teacher_classes'))

    with get_db() as conn:
        enabled = teacher_is_enabled(conn, current_user.id)
        classes = list_classes_for_teacher(conn, current_user.id) if enabled else []
    return render_template(
        'teacher_classes.html',
        teacher_enabled=enabled,
        classes=classes,
        class_subjects=_revision_plan_scope_options(),
        active_member_cap=CLASS_ACTIVE_MEMBER_CAP,
    )


@app.post('/teacher/classes/<int:class_id>/rotate-code')
@login_required
def teacher_class_rotate_code(class_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('teacher_classes', 'Session expired — try again.', 'error')
        return redirect(url_for('teacher_classes'))
    try:
        with get_db() as conn:
            updated = rotate_join_code(conn, current_user.id, class_id)
    except ValueError as exc:
        flash_for('teacher_classes', _class_value_error_flash(exc), 'error')
        return redirect(url_for('teacher_classes'))
    flash_for('teacher_classes', f'New join code: {updated["join_code"]}.', 'success')
    return redirect(url_for('teacher_classes'))


@app.post('/teacher/classes/<int:class_id>/archive')
@login_required
def teacher_class_archive(class_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('teacher_classes', 'Session expired — try again.', 'error')
        return redirect(url_for('teacher_classes'))
    try:
        with get_db() as conn:
            archive_class(conn, current_user.id, class_id)
    except ValueError as exc:
        flash_for('teacher_classes', _class_value_error_flash(exc), 'error')
        return redirect(url_for('teacher_classes'))
    flash_for('teacher_classes', 'Class archived. Students will not be able to join it.', 'success')
    return redirect(url_for('teacher_classes'))


@app.get('/teacher/classes/<int:class_id>/roster')
@login_required
def teacher_class_roster(class_id):
    with get_db() as conn:
        if not teacher_owns_class(conn, current_user.id, class_id):
            abort(404)
        klass = get_class_for_teacher(conn, current_user.id, class_id)
        roster = enrich_roster(conn, list_roster(conn, current_user.id, class_id))
        aggregates = class_aggregates(conn, current_user.id, class_id)
        pending_invites = list_pending_invites_for_class(conn, current_user.id, class_id)
    return render_template(
        'teacher_class_roster.html',
        klass=klass,
        roster=roster,
        aggregates=aggregates,
        pending_invites=pending_invites,
        active_member_cap=CLASS_ACTIVE_MEMBER_CAP,
    )


@app.post('/teacher/classes/<int:class_id>/invites')
@login_required
def teacher_class_invite(class_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('teacher_class_roster', 'Session expired — try again.', 'error')
        return redirect(url_for('teacher_class_roster', class_id=class_id))
    try:
        with get_db() as conn:
            if not teacher_owns_class(conn, current_user.id, class_id):
                abort(404)
            target = _invite_target_user(conn, request.form.get('handle'))
            invite = invite_student(conn, current_user.id, class_id, target.id)
            klass = get_class_for_teacher(conn, current_user.id, class_id)
            _notify_class_invite(
                conn, target.id, current_user.handle, invite['id'], klass['name'],
            )
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        flash_for('teacher_class_roster', _class_value_error_flash(exc), 'error')
        return redirect(url_for('teacher_class_roster', class_id=class_id))
    flash_for(
        'teacher_class_roster',
        f'Invite sent to @{target.handle}. They must accept after reading the disclosure — they are not on the roster yet.',
        'success',
    )
    return redirect(url_for('teacher_class_roster', class_id=class_id))


@app.post('/teacher/classes/<int:class_id>/invites/<int:invite_id>/cancel')
@login_required
def teacher_class_cancel_invite(class_id, invite_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('teacher_class_roster', 'Session expired — try again.', 'error')
        return redirect(url_for('teacher_class_roster', class_id=class_id))
    try:
        with get_db() as conn:
            cancel_invite(conn, current_user.id, class_id, invite_id)
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        flash_for('teacher_class_roster', _class_value_error_flash(exc), 'error')
        return redirect(url_for('teacher_class_roster', class_id=class_id))
    flash_for('teacher_class_roster', 'Invite cancelled.', 'success')
    return redirect(url_for('teacher_class_roster', class_id=class_id))


@app.get('/teacher/classes/<int:class_id>/audit')
@login_required
def teacher_class_audit(class_id):
    with get_db() as conn:
        if not teacher_owns_class(conn, current_user.id, class_id):
            abort(404)
        klass = get_class_for_teacher(conn, current_user.id, class_id)
        events = [
            serialize_audit_event(row)
            for row in list_class_audit(conn, current_user.id, class_id)
        ]
    return render_template(
        'teacher_class_audit.html',
        klass=klass,
        events=events,
    )


@app.get('/teacher/classes/<int:class_id>/roster.csv')
@login_required
def teacher_class_roster_csv(class_id):
    try:
        with get_db() as conn:
            filename, body = roster_csv(conn, current_user.id, class_id)
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        raise
    return _class_csv_response(filename, body)


@app.get('/teacher/classes/<int:class_id>/assignments.csv')
@login_required
def teacher_class_assignments_csv(class_id):
    try:
        with get_db() as conn:
            filename, body = assignments_csv(conn, current_user.id, class_id)
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        raise
    return _class_csv_response(filename, body)


@app.post('/teacher/classes/<int:class_id>/members/<int:student_id>/remove')
@login_required
def teacher_class_remove_member(class_id, student_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('teacher_class_roster', 'Session expired — try again.', 'error')
        return redirect(url_for('teacher_class_roster', class_id=class_id))
    try:
        with get_db() as conn:
            remove_student(conn, current_user.id, class_id, student_id)
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        flash_for('teacher_class_roster', _class_value_error_flash(exc), 'error')
        return redirect(url_for('teacher_class_roster', class_id=class_id))
    flash_for('teacher_class_roster', 'Student removed from the class.', 'success')
    return redirect(url_for('teacher_class_roster', class_id=class_id))


@app.get('/teacher/classes/<int:class_id>/students/<int:student_id>')
@login_required
def teacher_student_progress(class_id, student_id):
    try:
        with get_db() as conn:
            if not teacher_owns_class(conn, current_user.id, class_id):
                abort(404)
            klass = get_class_for_teacher(conn, current_user.id, class_id)
            progress = student_progress(conn, current_user.id, class_id, student_id)
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        raise
    return render_template(
        'teacher_student_progress.html',
        klass=klass,
        progress=progress,
    )


def _assignment_form_payload(form):
    scope = (form.get('scope') or '').strip()
    level = subject = topic = course = ''
    if scope.count(':') >= 2:
        parts = scope.split(':')
        level, subject, topic = parts[0], parts[1], parts[2]
        course = parts[3] if len(parts) > 3 else ''
    payload = {
        'level': level or form.get('level'),
        'subject': subject or form.get('subject'),
        'topic': topic or form.get('topic'),
        'course': course or form.get('course'),
        'difficulty': form.get('difficulty') or GENERATOR_DEFAULT_DIFFICULTY,
        'mode': form.get('mode') or GENERATOR_DEFAULT_MODE,
        'count': form.get('count') or 5,
        'all': form.get('all') or form.get('assign_all'),
        'student_ids': form.getlist('student_ids'),
        'preview_id': form.get('preview_id'),
    }
    return payload


@app.route('/teacher/classes/<int:class_id>/assignments', methods=['GET', 'POST'])
@login_required
def teacher_class_assignments(class_id):
    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            flash_for('teacher_class_assignments', 'Session expired — try again.', 'error')
            return redirect(url_for('teacher_class_assignments', class_id=class_id))
        payload = _assignment_form_payload(request.form)
        action = (request.form.get('action') or 'assign').strip()
        try:
            with get_db() as conn:
                if not teacher_owns_class(conn, current_user.id, class_id):
                    abort(404)
                if action == 'preview':
                    preview = _teacher_preview_assignment(
                        conn, current_user.id, class_id, payload,
                    )
                    klass = get_class_for_teacher(conn, current_user.id, class_id)
                    roster = list_roster(conn, current_user.id, class_id)
                    assignments = list_assignments_for_teacher(
                        conn, current_user.id, class_id,
                    )
                    return render_template(
                        'teacher_class_assignments.html',
                        klass=klass,
                        roster=roster,
                        assignments=assignments,
                        preview=serialize_preview(preview),
                        catalogue=_live_catalogue_topics(),
                        max_questions=MAX_ASSIGNMENT_QUESTIONS,
                        form=payload,
                    )
                created = _teacher_create_assignment(
                    conn, current_user.id, class_id, payload,
                )
        except ValueError as exc:
            if str(exc) == 'not_found':
                abort(404)
            flash_for('teacher_class_assignments', _class_value_error_flash(exc), 'error')
            return redirect(url_for('teacher_class_assignments', class_id=class_id))
        flash_for('teacher_class_assignment', 'Set work assigned. Students cannot reroll these questions.', 'success')
        return redirect(url_for(
            'teacher_class_assignment', class_id=class_id, assignment_id=created['id'],
        ))

    with get_db() as conn:
        if not teacher_owns_class(conn, current_user.id, class_id):
            abort(404)
        klass = get_class_for_teacher(conn, current_user.id, class_id)
        roster = list_roster(conn, current_user.id, class_id)
        assignments = list_assignments_for_teacher(conn, current_user.id, class_id)
    return render_template(
        'teacher_class_assignments.html',
        klass=klass,
        roster=roster,
        assignments=assignments,
        preview=None,
        catalogue=_live_catalogue_topics(),
        max_questions=MAX_ASSIGNMENT_QUESTIONS,
        form=None,
    )


@app.get('/teacher/classes/<int:class_id>/assignments/<int:assignment_id>')
@login_required
def teacher_class_assignment(class_id, assignment_id):
    try:
        with get_db() as conn:
            if not teacher_owns_class(conn, current_user.id, class_id):
                abort(404)
            klass = get_class_for_teacher(conn, current_user.id, class_id)
            assignment = get_assignment_for_teacher(
                conn, current_user.id, class_id, assignment_id,
            )
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        raise
    return render_template(
        'teacher_class_assignment.html',
        klass=klass,
        assignment=serialize_teacher_assignment(assignment),
    )


@app.route('/classes', methods=['GET', 'POST'])
@login_required
def student_classes():
    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            flash_for('student_classes', 'Session expired — try again.', 'error')
            return redirect(url_for('student_classes'))
        disclosed = (request.form.get('disclosed') or '').strip() in ('1', 'on', 'true', 'yes')
        try:
            with get_db() as conn:
                join_class(
                    conn,
                    current_user.id,
                    request.form.get('code'),
                    disclosed=disclosed,
                )
        except ValueError as exc:
            flash_for('student_classes', _class_value_error_flash(exc), 'error')
            return redirect(url_for('student_classes'))
        flash_for('student_classes', 'You joined the class. Only the teacher can take you off it.', 'success')
        return redirect(url_for('student_classes'))

    with get_db() as conn:
        classes = list_classes_for_student(conn, current_user.id)
        class_work = list_class_work_for_student(conn, current_user.id)
        pending_invites = list_pending_invites_for_student(conn, current_user.id)
    return render_template(
        'student_classes.html',
        classes=classes,
        class_work=class_work,
        pending_invites=pending_invites,
        join_disclosure=JOIN_DISCLOSURE,
        active_member_cap=CLASS_ACTIVE_MEMBER_CAP,
    )


@app.post('/classes/invites/<int:invite_id>/accept')
@login_required
def student_class_invite_accept(invite_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('student_classes', 'Session expired — try again.', 'error')
        return redirect(url_for('student_classes'))
    disclosed = (request.form.get('disclosed') or '').strip() in ('1', 'on', 'true', 'yes')
    try:
        with get_db() as conn:
            accept_invite(conn, current_user.id, invite_id, disclosed=disclosed)
            mark_class_invite_notifications_read(conn, current_user.id, invite_id)
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        flash_for('student_classes', _class_value_error_flash(exc), 'error')
        return redirect(url_for('student_classes'))
    flash_for('student_classes', 'You joined the class. Only the teacher can take you off it.', 'success')
    return redirect(url_for('student_classes'))


@app.post('/classes/invites/<int:invite_id>/decline')
@login_required
def student_class_invite_decline(invite_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('student_classes', 'Session expired — try again.', 'error')
        return redirect(url_for('student_classes'))
    try:
        with get_db() as conn:
            decline_invite(conn, current_user.id, invite_id)
            mark_class_invite_notifications_read(conn, current_user.id, invite_id)
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        flash_for('student_classes', _class_value_error_flash(exc), 'error')
        return redirect(url_for('student_classes'))
    flash_for('student_classes', 'Invite declined.', 'success')
    return redirect(url_for('student_classes'))


@app.get('/class-work')
@login_required
def student_class_work():
    with get_db() as conn:
        items = list_class_work_for_student(conn, current_user.id)
    return render_template('student_class_work.html', items=items)


@app.route('/class-work/<int:assignment_id>', methods=['GET', 'POST'])
@login_required
def student_class_work_detail(assignment_id):
    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            flash_for('student_class_work_detail', 'Session expired — try again.', 'error')
            return redirect(url_for('student_class_work_detail', assignment_id=assignment_id))
        try:
            with get_db() as conn:
                work = submit_student_answer(
                    conn,
                    current_user.id,
                    assignment_id,
                    request.form.get('index'),
                    request.form.get('user_answer'),
                )
        except ValueError as exc:
            if str(exc) == 'not_found':
                abort(404)
            flash_for('student_class_work_detail', _class_value_error_flash(exc), 'error')
            return redirect(url_for('student_class_work_detail', assignment_id=assignment_id))
        _record_set_work_answer(assignment_id, work)
        flash_for('student_class_work_detail', 'Answer checked.', 'success')
        return redirect(url_for('student_class_work_detail', assignment_id=assignment_id))

    try:
        with get_db() as conn:
            work = get_class_work_for_student(conn, current_user.id, assignment_id)
    except ValueError as exc:
        if str(exc) == 'not_found':
            abort(404)
        raise
    return render_template(
        'student_class_work_detail.html',
        work=serialize_student_work(work),
    )


@app.route('/profile/settings', methods=['GET', 'POST'])
@login_required
def profile_settings():
    errors = {}
    with get_db() as conn:
        settings = get_profile_settings(conn, current_user.id)
        api_token_sessions = list_user_tokens(conn, current_user.id)

    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            errors['form'] = 'Your session expired. Please try again.'
        elif request.form.get('action') == 'revoke_all_api_tokens':
            with get_db() as conn:
                revoke_all_tokens(conn, current_user.id)
            flash_for('profile_settings', 'All app sessions have been signed out.', 'success')
            return redirect(url_for('profile_settings'))
        elif request.form.get('action') == 'send_test_digest':
            cfg = mail_config()
            if not cfg['enabled'] and cfg['provider'] != 'console':
                flash_for(
                    'profile_settings',
                    'Email sending is not enabled yet. See docs/EMAIL_SETUP.md when you launch.',
                    'error',
                )
            else:
                with get_db() as conn:
                    ok, err = send_test_weekly_digest(
                        conn,
                        current_user,
                        topic_label_fn=_topic_label,
                    )
                if ok:
                    flash_for('profile_settings', 'Test recap email sent (check your inbox or server logs).', 'success')
                else:
                    flash_for('profile_settings', f'Could not send test email: {err}', 'error')
            return redirect(url_for('profile_settings'))
        elif request.form.get('action') == 'change_password':
            current_password = request.form.get('current_password', '')
            new_password = request.form.get('new_password', '')
            confirm = request.form.get('confirm_new_password', '')
            if not current_user.check_password(current_password):
                flash_for('profile_settings', 'Current password is incorrect.', 'error')
            else:
                msg = validate_password(new_password)
                if msg:
                    flash_for('profile_settings', msg, 'error')
                elif new_password != confirm:
                    flash_for('profile_settings', 'New passwords do not match.', 'error')
                else:
                    with get_db() as conn:
                        current_user.set_password(conn, new_password)
                    flash_for('profile_settings', 'Password updated.', 'success')
            return redirect(url_for('profile_settings'))
        elif request.form.get('action') == 'resend_verification':
            if current_user.email_verified:
                flash_for('profile_settings', 'Your email is already confirmed.', 'success')
            else:
                with get_db() as conn:
                    raw = create_email_verification_token(conn, current_user.id)
                    _send_verify_email(current_user, raw)
                flash_for('profile_settings', 'Confirmation email sent.', 'success')
            return redirect(url_for('profile_settings'))
        elif request.form.get('action') == 'replay_guide_intro':
            with get_db() as conn:
                current = get_profile_settings(conn, current_user.id)
                updated = _settings_to_json(current)
                updated['guide'] = {'origin': False}
                update_profile_settings(conn, current_user.id, updated)
            flash_for('index', 'Intro will play on Practice.', 'success')
            return redirect(url_for('index'))
        elif request.form.get('action') == 'replay_tour':
            # E10 phase 6: "Replay the tour" starts the app tour again from Practice (guide.js sees the run in the guide state)
            with get_db() as conn:
                start_app_tour(conn, current_user.id)
            return redirect(url_for('index'))
        elif request.form.get('action') in ('replay_arrival', 'replay_welcome'):
            # E10: one "Replay the arrival" button (Settings) plays the film again on /welcome from scene 1. The E7
            # replay_welcome action is the same thing and stays accepted (an old cached settings page); replay_guide_intro
            # above is kept for the same reason and plays the story part on the next page.
            with get_db() as conn:
                set_welcome_state(conn, current_user.id, done=False)
            return redirect(url_for('welcome'))
        else:
            updated = {
                'profile_visibility': request.form.get('profile_visibility', VISIBILITY_FOLLOWERS),
                'show_member_since': request.form.get('show_member_since') == '1',
                'show_last_topic': request.form.get('show_last_topic') == '1',
                'show_last_activity': request.form.get('show_last_activity') == '1',
                'show_lesson_progress': request.form.get('show_lesson_progress') == '1',
                'show_quiz_stats': request.form.get('show_quiz_stats') == '1',
                'show_shared_questions': request.form.get('show_shared_questions') == '1',
                'auto_share_quiz': request.form.get('auto_share_quiz') == '1',
                'auto_share_lesson': request.form.get('auto_share_lesson') == '1',
                'default_share_visibility': request.form.get(
                    'default_share_visibility',
                    VISIBILITY_FOLLOWERS,
                ),
                'show_study_streak': request.form.get('show_study_streak') == '1',
                'show_milestones': request.form.get('show_milestones') == '1',
                'email_weekly_digest': request.form.get('email_weekly_digest') == '1',
                'show_accuracy_leaderboard': request.form.get('show_accuracy_leaderboard') == '1',
                'sound_enabled': request.form.get('sound_enabled') == '1',
                'theme_preference': request.form.get('theme_preference', THEME_SYSTEM),
                'motion_preference': request.form.get('motion_preference', MOTION_SYSTEM),
                'zorp_sound': request.form.get('zorp_sound', ZORP_SOUND_OFF),
                'celebration_mode': request.form.get('celebration_mode', CELEBRATION_FULL),
                'perfect_as_card': request.form.get('perfect_as_card') == '1',
            }
            with get_db() as conn:
                if (
                    request.form.get('avatar_face')
                    or request.form.get('avatar_bg')
                    or 'avatar_extra' in request.form
                ):
                    previous_avatar = settings.get('avatar')
                    updated['avatar'] = _save_avatar_for_user(
                        conn,
                        current_user.id,
                        _avatar_from_request_data(request.form, previous_avatar),
                        previous=previous_avatar,
                    )
                update_profile_settings(conn, current_user.id, updated)
                settings = get_profile_settings(conn, current_user.id)
                api_token_sessions = list_user_tokens(conn, current_user.id)
            flash_for('profile_settings', 'Settings saved.', 'success')
            return redirect(url_for('profile_settings'))

    with get_db() as conn:
        extra_options = avatar_extra_options(conn, current_user.id, settings.get('avatar'))

    return render_template(
        'profile_settings.html',
        settings=settings,
        api_token_sessions=api_token_sessions,
        mail_configured=mail_config()['enabled'] or mail_config()['provider'] == 'console',
        visibility_choices=VISIBILITY_CHOICES,
        profile_visibility_label=PROFILE_VISIBILITY_LABELS.get(
            settings.get('profile_visibility', VISIBILITY_FOLLOWERS),
            'Followers only',
        ),
        errors=errors,
        public_profile_url=_public_profile_url(current_user.handle),
        avatar_faces=AVATAR_FACES,
        avatar_backgrounds=AVATAR_BACKGROUNDS,
        avatar_extras=AVATAR_EXTRAS,
        avatar_extra_options=extra_options,
    )


@app.route('/me/delete', methods=['GET', 'POST'])
@login_required
def account_delete():
    blocked = _require_verified_email()
    if blocked:
        return blocked
    error = None
    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            error = 'Your session expired. Please try again.'
        elif not current_user.check_password(request.form.get('password', '')):
            error = 'Password is incorrect.'
        elif normalize_handle(request.form.get('confirm_handle', '')) != current_user.handle:
            error = 'Type your handle exactly to confirm deletion.'
        else:
            user_id = current_user.id
            with get_db() as conn:
                delete_user_account(conn, user_id)
            logout_user()
            flash_for('index', 'Your account has been deleted.', 'success')
            return redirect(url_for('index'))
    return render_template('account_delete.html', error=error)


@app.route('/me/export')
@login_required
def account_export():
    blocked = _require_verified_email()
    if blocked:
        return blocked
    allowed, _rem = _auth_rate_limit('export', EXPORT_DAILY_LIMIT)
    if not allowed:
        flash_for('profile_settings', 'Export limit reached. Try again tomorrow.', 'error')
        return redirect(url_for('profile_settings'))
    with get_db() as conn:
        payload = build_user_export(conn, current_user.id)
    body = json.dumps(payload, indent=2, default=str)
    filename = f"problem-bank-export-{current_user.handle}-{date.today().isoformat()}.json"
    response = Response(body, mimetype='application/json')
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@app.get('/api/v1/me/export')
@login_required
def api_v1_me_export():
    if not current_user.email_verified:
        return _api_error('Confirm your email before exporting data', 403, 'email_unverified')
    allowed, remaining = _api_rate_limit('export', EXPORT_DAILY_LIMIT)
    if not allowed:
        return _api_error('Export limit reached', 429, 'rate_limited')
    with get_db() as conn:
        payload = build_user_export(conn, current_user.id)
    return jsonify({'ok': True, 'export': payload, 'rate_limit_remaining': remaining})


@app.route('/email/unsubscribe')
def email_unsubscribe():
    token = (request.args.get('token') or '').strip()
    secret = app.secret_key
    user_id = verify_unsubscribe_token(token, secret)
    if not user_id:
        return render_template('email_unsubscribe.html', ok=False, message='Invalid or expired link.')

    with get_db() as conn:
        user = User.get_by_id(conn, user_id)
        if not user or not user.is_active:
            return render_template('email_unsubscribe.html', ok=False, message='Account not found.')
        disable_weekly_digest(conn, user_id)

    return render_template(
        'email_unsubscribe.html',
        ok=True,
        message='You have been unsubscribed from weekly recap emails.',
        handle=user.handle,
    )


@app.post('/api/v1/me/email/test-digest')
@login_required
def api_v1_test_digest():
    cfg = mail_config()
    if not cfg['enabled'] and cfg['provider'] != 'console':
        return _api_error(
            'Email sending is not enabled. See docs/EMAIL_SETUP.md.',
            503,
            'mail_not_configured',
        )
    with get_db() as conn:
        ok, err = send_test_weekly_digest(
            conn,
            current_user,
            topic_label_fn=_topic_label,
        )
    if not ok:
        return _api_error(err or 'Send failed', 502, 'mail_send_failed')
    return jsonify({'ok': True, 'message': 'Test digest sent'})


@app.get('/api/v1/me/email/digest-preview')
@login_required
def api_v1_digest_preview():
    with get_db() as conn:
        payload = build_weekly_digest_payload(
            conn,
            current_user,
            topic_label_fn=_topic_label,
        )
    return jsonify({
        'ok': True,
        'preview': {
            'subject': render_digest_subject(payload),
            'text': render_digest_text(payload),
            'html': render_digest_html(payload),
            'week_key': payload['week_key'],
        },
    })


@app.route('/u/<handle>')
def public_profile(handle):
    with get_db() as conn:
        target = get_user_by_handle(conn, handle)
    if not target or not target.is_active:
        return 'User not found', 404

    viewer_id = current_user.id if current_user.is_authenticated else None
    context = _build_public_profile_context(target, viewer_id)
    if context is None:
        return render_template(
            'public_profile_private.html',
            profile_user=target,
        )

    return render_template('public_profile.html', **context)


@app.route('/u/<handle>/followers')
def public_profile_followers(handle):
    with get_db() as conn:
        target = get_user_by_handle(conn, handle)
        if not target or not target.is_active:
            return 'User not found', 404
        settings = get_profile_settings(conn, target.id)
        viewer_id = current_user.id if current_user.is_authenticated else None
        if not can_view_profile(conn, viewer_id, target.id, settings):
            return render_template('public_profile_private.html', profile_user=target)
        users = list_followers(conn, target.id, limit=100)
        attach_avatars(conn, users)

    for item in users:
        item['profile_url'] = _public_profile_url(item['handle'])
    return render_template(
        'follow_list.html',
        profile_user=target,
        list_title='Followers',
        users=users,
    )


@app.route('/u/<handle>/following')
def public_profile_following(handle):
    with get_db() as conn:
        target = get_user_by_handle(conn, handle)
        if not target or not target.is_active:
            return 'User not found', 404
        settings = get_profile_settings(conn, target.id)
        viewer_id = current_user.id if current_user.is_authenticated else None
        if not can_view_profile(conn, viewer_id, target.id, settings):
            return render_template('public_profile_private.html', profile_user=target)
        users = list_following(conn, target.id, limit=100)
        attach_avatars(conn, users)

    for item in users:
        item['profile_url'] = _public_profile_url(item['handle'])
    return render_template(
        'follow_list.html',
        profile_user=target,
        list_title='Following',
        users=users,
    )


@app.post('/u/<handle>/follow')
@login_required
def follow_user_route(handle):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('index', 'Your session expired. Please try again.', 'error')
        return redirect(request.referrer or url_for('index'))

    with get_db() as conn:
        target = get_user_by_handle(conn, handle)
        if not target or not target.is_active:
            flash_for('index', 'User not found.', 'error')
            return redirect(url_for('index'))
        if target.id == current_user.id:
            return redirect(_public_profile_url(handle))
        followed = follow_user(conn, current_user.id, target.id)
        if followed:
            _notify_new_follower(conn, target.id, current_user.handle)

    flash_for('public_profile', f'You are now following @{target.handle}.', 'success')
    return redirect(_public_profile_url(handle))


@app.post('/u/<handle>/unfollow')
@login_required
def unfollow_user_route(handle):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('index', 'Your session expired. Please try again.', 'error')
        return redirect(request.referrer or url_for('index'))

    with get_db() as conn:
        target = get_user_by_handle(conn, handle)
        if not target:
            flash_for('index', 'User not found.', 'error')
            return redirect(url_for('index'))
        unfollow_user(conn, current_user.id, target.id)

    flash_for('public_profile', f'You unfollowed @{target.handle}.', 'success')
    return redirect(_public_profile_url(handle))


@app.route('/search')
def site_search():
    query = (request.args.get('q') or '').strip()
    topics = []
    users = []
    error = None
    if query:
        viewer_id = current_user.id if current_user.is_authenticated else None
        _, topics, user_rows, error = _unified_search(query, viewer_id=viewer_id)
        users = _serialize_user_search_results(user_rows)

    return render_template(
        'search.html',
        query=query,
        topics=topics,
        users=users,
        error=error,
    )


@app.route('/users/search')
def user_search_redirect():
    return redirect(url_for('site_search', q=request.args.get('q', '')))


@app.get('/api/v1/search')
def api_v1_search():
    query = (request.args.get('q') or '').strip()
    try:
        limit = int(request.args.get('limit', 8))
    except (TypeError, ValueError):
        limit = 8
    limit = min(max(limit, 1), 20)

    viewer_id = current_user.id if current_user.is_authenticated else None
    normalized, topics, user_rows, error = _unified_search(
        query,
        viewer_id=viewer_id,
        limit_topics=limit,
        limit_users=limit,
    )
    if error:
        return _api_error(error, 400, 'query_too_short')

    return jsonify({
        'ok': True,
        'query': normalized,
        'topics': topics,
        'users': _serialize_user_search_results(user_rows),
    })


@app.get('/api/v1/users/search')
def api_v1_search_users():
    query = (request.args.get('q') or '').strip()
    try:
        limit = int(request.args.get('limit', 20))
    except (TypeError, ValueError):
        limit = 20

    viewer_id = current_user.id if current_user.is_authenticated else None
    normalized, _, user_rows, error = _unified_search(
        query,
        viewer_id=viewer_id,
        limit_topics=0,
        limit_users=limit,
    )
    if error:
        return _api_error(error, 400, 'query_too_short')

    return jsonify({
        'ok': True,
        'query': normalize_handle(query),
        'users': _serialize_user_search_results(user_rows),
    })


@app.get('/api/v1/me/following/search')
@login_required
def api_v1_search_following():
    query = (request.args.get('q') or '').strip()
    normalized = normalize_handle(query)
    if not normalized:
        return jsonify({'ok': True, 'query': '', 'users': []})

    try:
        limit = int(request.args.get('limit', 8))
    except (TypeError, ValueError):
        limit = 8

    with get_db() as conn:
        rows = search_following_by_handle(
            conn,
            current_user.id,
            normalized,
            limit=limit,
        )

    return jsonify({
        'ok': True,
        'query': normalized,
        'users': _serialize_user_search_results(rows),
    })


@app.get('/api/v1/users/<handle>/profile')
def api_v1_user_profile(handle):
    target = _resolve_active_user_by_handle(handle)
    if not target:
        return _api_error('User not found', 404, 'user_not_found')

    viewer_id = current_user.id if current_user.is_authenticated else None
    profile = _build_public_profile_json(target, viewer_id)
    if profile is None:
        return jsonify({
            'ok': False,
            'error': 'Profile is not accessible',
            'code': 'profile_private',
            'profile': {'handle': target.handle},
        }), 403

    return jsonify({'ok': True, 'profile': profile})


@app.post('/api/v1/users/<handle>/follow')
@login_required
def api_v1_follow_user(handle):
    target = _resolve_active_user_by_handle(handle)
    if not target:
        return _api_error('User not found', 404, 'user_not_found')
    if target.id == current_user.id:
        return _api_error('You cannot follow yourself', 400, 'self_follow')

    with get_db() as conn:
        if is_blocked(conn, current_user.id, target.id):
            return _api_error('Cannot follow a blocked user', 403, 'blocked')
        if is_following(conn, current_user.id, target.id):
            unfollow_user(conn, current_user.id, target.id)
            following = False
        else:
            followed = follow_user(conn, current_user.id, target.id)
            following = True
            if followed:
                _notify_new_follower(conn, target.id, current_user.handle)
        followers_count = follower_count(conn, target.id)

    return jsonify({
        'ok': True,
        'handle': target.handle,
        'following': following,
        'followers_count': followers_count,
    })


@app.delete('/api/v1/users/<handle>/follow')
@login_required
def api_v1_unfollow_user(handle):
    target = _resolve_active_user_by_handle(handle)
    if not target:
        return _api_error('User not found', 404, 'user_not_found')
    if target.id == current_user.id:
        return _api_error('You cannot unfollow yourself', 400, 'self_follow')

    with get_db() as conn:
        unfollow_user(conn, current_user.id, target.id)
        followers_count = follower_count(conn, target.id)

    return jsonify({
        'ok': True,
        'handle': target.handle,
        'following': False,
        'followers_count': followers_count,
    })


@app.post('/api/v1/problems/option-note')
def api_v1_problems_option_note():
    """The note for one wrong multiple-choice pick (docs/GCSE_MATHS_HINTS.md Phase 4).

    Reads only the practice problem in the session (never the request) and answers ``{'ok': True, 'note': text}``;
    the text is '' when the pick is the key or has no note. Works for guests. The page sends the letter it picked and
    the ``qid`` it was served, so a stale tab cannot read the note of a newer question. A Quick Test or lesson quiz
    question has no note until its results page.
    """
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')
    letter = str(payload.get('letter') or '').strip().upper()
    if len(letter) != 1 or letter not in 'ABCD':
        return _api_error('letter must be A, B, C or D', 400, 'invalid_letter')
    stored = session.get('last_problem_payload') or {}
    problem = stored.get('problem') or {}
    if not isinstance(problem, dict) or not problem.get('options') or not problem.get('correct_answer'):
        return _api_error('Generate a question first, then answer it', 400, 'session_required')
    if stored.get('source') == 'quicktest' or stored.get('mode') == 'lesson':
        return _api_error('Notes appear on the results page', 403, 'not_available')
    if str(payload.get('qid') or '') != option_notes.fingerprint(problem):
        return _api_error('Problem mismatch', 409, 'session_mismatch')
    # A cap per question, counted in the signed session cookie: nothing about the pupil is written to the database
    # (a daily count of wrong picks would be a per-child record). A new question starts a new count.
    qid = str(payload.get('qid') or '')
    seen = session.get('on_n')
    count = seen[1] if isinstance(seen, list) and len(seen) == 2 and seen[0] == qid and isinstance(seen[1], int) else 0
    if not _rate_limits_disabled() and count >= OPTION_NOTE_PER_QUESTION_LIMIT:
        return _api_error('Hint limit reached for this question', 429, 'rate_limited', rate_limit_remaining=0)
    session['on_n'] = [qid, count + 1]
    return jsonify({'ok': True, 'note': option_notes.picked_note(problem, letter)})


@app.post('/api/v1/problems/check')
def api_v1_problems_check():
    from generators.shared.answer_checkers import (
        MAX_USER_ANSWER_LEN,
        SYMPY_ANSWER_TYPES,
        check_answer,
        problem_answer_form,
        problem_answer_prereqs,
    )
    from generators.shared.answer_units import problem_question_text

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')

    user_answer = payload.get('user_answer')
    if user_answer is None or str(user_answer).strip() == '':
        return _api_error('user_answer is required', 400, 'missing_fields')
    if len(str(user_answer)) > MAX_USER_ANSWER_LEN:
        return _api_error('user_answer is too long', 400, 'answer_too_long')

    stored = session.get('last_problem_payload') or {}
    problem = stored.get('problem') or {}
    partial_field = False
    session_bound = problem.get('correct_answer_raw') is not None

    if session_bound:
        stored_raw = str(problem['correct_answer_raw'])
        stored_type = problem.get('answer_type') or 'number'
        correct_answer_raw = stored_raw
        answer_type = stored_type
        level = stored.get('level') or ''
        subject = stored.get('subject') or ''
        topic = stored.get('topic') or ''
        difficulty = stored.get('difficulty') or 'foundational'
        client_raw = payload.get('correct_answer_raw')
        client_type = payload.get('answer_type')
        client_raw_s = str(client_raw) if client_raw is not None else None
        if client_raw_s is not None:
            field_sep = '\x1e' if '\x1e' in stored_raw else '|'
            stored_parts = stored_raw.split(field_sep)
            field_match = False
            if (
                stored_type == 'number_fields'
                and client_type
                and client_type != 'number_fields'
            ):
                part_index = payload.get('part_index')
                if part_index is not None:
                    try:
                        pi = int(part_index)
                    except (TypeError, ValueError):
                        pi = None
                    if pi is not None and 0 <= pi < len(stored_parts):
                        field_match = client_raw_s == stored_parts[pi]
                if not field_match:
                    field_match = client_raw_s in stored_parts
                if (
                    not field_match
                    and client_raw_s == stored_raw
                    and len(stored_parts) == 1
                ):
                    field_match = True
            if client_raw_s != stored_raw:
                if field_match:
                    partial_field = True
                    correct_answer_raw = client_raw_s
                    answer_type = client_type
                else:
                    return _api_error('Problem mismatch', 403, 'session_mismatch')
            elif field_match:
                partial_field = True
                correct_answer_raw = client_raw_s
                answer_type = client_type
        if (
            not partial_field
            and client_type is not None
            and client_type != stored_type
        ):
            return _api_error('Problem mismatch', 403, 'session_mismatch')
    else:
        correct_answer_raw = str(payload.get('correct_answer_raw') or '').strip()
        answer_type = (payload.get('answer_type') or 'number').strip()
        level = (payload.get('level') or '').strip()
        subject = (payload.get('subject') or '').strip()
        topic = (payload.get('topic') or '').strip()
        difficulty = (payload.get('difficulty') or 'foundational').strip()
        if not correct_answer_raw:
            return _api_error('correct_answer_raw is required', 400, 'missing_fields')
        # SymPy-backed types must use server-stored problem metadata (no client-chosen type).
        if answer_type in SYMPY_ANSWER_TYPES:
            return _api_error(
                'Generate a question first, then check your answer',
                400,
                'session_required',
            )

    # The units the question asks for come from the stored problem only (never from the request).
    question_text = problem_question_text(problem) if session_bound else None
    try:
        if not partial_field and answer_type == 'number_fields':
            from generators.shared.answer_checkers import check_number_fields
            field_types = problem.get('answer_field_types') if session_bound else None
            result = check_number_fields(
                correct_answer_raw,
                user_answer,
                field_types=field_types,
                question=question_text,
            )
        else:
            # The required written form and the subject letter come from the stored problem only.
            result = check_answer(
                answer_type,
                correct_answer_raw,
                user_answer,
                form=problem_answer_form(problem) if session_bound and not partial_field else None,
                subject=problem.get('answer_subject') if session_bound and not partial_field else None,
                labels=problem.get('answer_labels') if session_bound and not partial_field else None,
                # Accepted orders for an ordered proof come from the stored problem only, never the request.
                prereqs=problem_answer_prereqs(problem) if session_bound and not partial_field else None,
                question=question_text,
                multi_part=partial_field,
            )
    except ValueError as exc:
        message = str(exc)
        if message.startswith('unknown_answer_type:'):
            return _api_error(message, 400, 'unknown_answer_type')
        return _api_error(message, 400, 'invalid_correct_answer')

    response = {'ok': True, **result}
    if session_bound and level in ('gcse', 'eursc') and subject in ('maths', 'maths67'):
        # A named slip instead of a bare "Not quite" (docs/GCSE_MATHS_HINTS.md, Phase 1). Session problem only,
        # computed from the stored key now and kept nowhere: no row, event, stat or log holds it.
        # European School maths reuses GCSE slots: the rules read the GCSE topic the question came from and the
        # message is reworded for the European School (docs/EURSC_MATHS_S4_S5_PLAN.md, section 6). S6-S7 maths
        # (subject maths67) names its own slips on the problem and needs no rewording
        # (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1).
        from generators.shared.misconceptions import diagnose

        eursc = level == 'eursc' and subject == 'maths'
        rules_topic = (problem.get('source_topic') or topic) if eursc else topic

        whole = not partial_field
        diagnosis = diagnose(
            problem,
            user_answer,
            result,
            answer_type=answer_type,
            correct_raw=correct_answer_raw,
            accepts=lambda text: bool(check_answer(
                answer_type,
                correct_answer_raw,
                text,
                form=problem_answer_form(problem) if whole else None,
                subject=problem.get('answer_subject') if whole else None,
                labels=problem.get('answer_labels') if whole else None,
                question=question_text,
                multi_part=partial_field,
            ).get('correct')),
            level=level,
            subject=subject,
            topic=rules_topic,
            form=problem_answer_form(problem) if whole else None,
            part=_checked_part_index(payload, problem, stored_type, correct_answer_raw) if partial_field else None,
        )
        if diagnosis is not None:
            response['feedback'] = eursc_value(diagnosis.message) if eursc else diagnosis.message
            if diagnosis.kind == 'misconception':
                response['hint'] = {'kind': 'misconception', 'id': diagnosis.rule_id}
        # The hint ladder (Phase 3): only when the practice page asks for it, never in Quick Test or a lesson quiz
        # (whose question is also the session problem: refused here even for a hand-made request), never after a right
        # answer, and not for an answer the checker could not read. Built from the session problem for this response
        # and kept nowhere. Pacing only: the page already carries the solution.
        if (
            payload.get('hint_ladder') is True
            and stored.get('source') != 'quicktest'
            and stored.get('mode') != 'lesson'
            and not result.get('correct')
            and not str(result.get('feedback') or '').startswith('Enter')
        ):
            from generators.shared.misconceptions import build_ladder

            slip = diagnosis.rule_id if diagnosis is not None and diagnosis.kind == 'misconception' else None
            try:
                ladder = build_ladder(
                    problem, topic=rules_topic, correct_raw=str(problem.get('correct_answer_raw') or ''), slip=slip,
                    slip_text=diagnosis.message if slip else '',
                )
                response['hint'] = eursc_value(ladder) if eursc else ladder
            except Exception:  # noqa: BLE001 - the ladder is a courtesy; the grade is already decided
                pass
    if current_user.is_authenticated and level and subject and topic:
        try:
            TOPICS[level][subject][topic]
        except KeyError:
            pass
        else:
            attempt_group_id = (payload.get('attempt_group_id') or '').strip() or None
            part_index = payload.get('part_index')
            part_total = payload.get('part_total')
            if part_index is not None:
                try:
                    part_index = int(part_index)
                except (TypeError, ValueError):
                    part_index = None
            if part_total is not None:
                try:
                    part_total = int(part_total)
                except (TypeError, ValueError):
                    part_total = None
            record_attempt = payload.get('record_attempt', True)
            if record_attempt is not False:
                attempt_id = _track_mcq_answered(
                    level,
                    subject,
                    topic,
                    difficulty,
                    str(user_answer).strip(),
                    result['normalized_correct'],
                    result['correct'],
                    attempt_group_id=attempt_group_id,
                    part_index=part_index,
                    part_total=part_total,
                    score=result.get('score'),
                    score_total=result.get('score_total'),
                )
                if attempt_id is not None:
                    response['attempt_id'] = attempt_id
                # E10 phase 4 (owner's answer 11): a typed check is a study day (streaks, badges). No activity event is
                # added here, so no effort point: the question already earned its point when it was generated.
                _record_study_activity(current_user.id)

    if session_bound and not partial_field:
        _note_recovery(bool(result.get('correct')), hint_sent=bool(response.get('hint')), bigger_seen=payload.get('bigger_hint') is True,
                       answer_seen=payload.get('answer_seen') is True)

    field_correct_raw = correct_answer_raw if partial_field else None
    cohort = _cohort_from_stored_problem(
        stored,
        result['correct'],
        field_correct_raw=field_correct_raw,
    )
    if cohort:
        response['cohort'] = cohort

    if current_user.is_authenticated:
        with get_db() as conn:
            response['practice_streak'] = get_practice_streak(conn, current_user.id)
    return jsonify(response)


@app.post('/api/v1/generator/mcq-answer')
@login_required
def api_v1_generator_mcq_answer():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')

    level = (payload.get('level') or '').strip()
    subject = (payload.get('subject') or '').strip()
    topic = (payload.get('topic') or '').strip()
    difficulty = (payload.get('difficulty') or 'foundational').strip()
    user_answer = (payload.get('user_answer') or '').strip().upper()[:1]

    if not level or not subject or not topic:
        return _api_error('level, subject, and topic are required', 400, 'missing_fields')
    if not user_answer:
        return _api_error('user_answer is required', 400, 'missing_fields')

    try:
        TOPICS[level][subject][topic]
    except KeyError:
        return _api_error('Invalid topic', 400, 'invalid_topic')

    stored = session.get('last_problem_payload') or {}
    problem = stored.get('problem') or {}
    if (
        stored.get('level') != level
        or stored.get('subject') != subject
        or stored.get('topic') != topic
        or not problem.get('correct_answer')
    ):
        return _api_error(
            'Generate a question first, then answer it',
            400,
            'session_required',
        )

    correct_answer = str(problem.get('correct_answer') or '').strip().upper()[:1]
    correct = user_answer == correct_answer

    # E11 Phase 2: the page sends a retry (after "Try again") as `retry: true`: checked and noted for the Recovery line, not
    # recorded as an attempt, so the first answer stays the one in the stats
    seen = payload.get('answer_seen') is True
    if payload.get('retry') is True:
        _note_recovery(correct, answer_seen=seen)
        return jsonify({'ok': True, 'correct': correct, 'correct_answer': correct_answer})
    _note_recovery(correct, answer_seen=seen)
    attempt_id = _track_mcq_answered(
        level,
        subject,
        topic,
        difficulty,
        user_answer,
        correct_answer,
        correct,
    )
    _record_study_activity(current_user.id)
    with get_db() as conn:
        streak = get_practice_streak(conn, current_user.id)

    body = {
        'ok': True,
        'correct': correct,
        'correct_answer': correct_answer,
        'practice_streak': streak,
    }
    if attempt_id is not None:
        body['attempt_id'] = attempt_id
    cohort = _cohort_from_stored_problem(stored, correct)
    if cohort:
        body['cohort'] = cohort
    return jsonify(body)


@app.get('/api/v1/me/settings')
@login_required
def api_v1_get_settings():
    with get_db() as conn:
        settings = get_profile_settings(conn, current_user.id)
    return jsonify({'ok': True, 'settings': _settings_to_json(settings)})


@app.patch('/api/v1/me/settings')
@login_required
def api_v1_patch_settings():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')

    allowed_keys = {
        'profile_visibility',
        'show_member_since',
        'show_last_topic',
        'show_last_activity',
        'show_lesson_progress',
        'show_quiz_stats',
        'show_shared_questions',
        'auto_share_quiz',
        'auto_share_lesson',
        'default_share_visibility',
        'show_study_streak',
        'show_milestones',
        'email_weekly_digest',
        'show_accuracy_leaderboard',
        'sound_enabled',
        'theme_preference',
        'motion_preference',
        'zorp_sound',
        'celebration_mode',
        'perfect_as_card',
        'avatar',
        'avatar_face',
        'avatar_bg',
        'avatar_extra',
        'guide',
        'zorp_outfit',
    }
    unknown = set(payload.keys()) - allowed_keys
    if unknown:
        return _api_error(
            f'Unknown field(s): {", ".join(sorted(unknown))}',
            400,
            'invalid_field',
        )

    if 'profile_visibility' in payload:
        visibility = payload['profile_visibility']
        if visibility not in VISIBILITY_CHOICES:
            return _api_error(
                f'profile_visibility must be one of: {", ".join(VISIBILITY_CHOICES)}',
                400,
                'invalid_visibility',
            )

    if 'default_share_visibility' in payload:
        share_visibility = payload['default_share_visibility']
        if share_visibility not in VISIBILITY_CHOICES:
            return _api_error(
                f'default_share_visibility must be one of: {", ".join(VISIBILITY_CHOICES)}',
                400,
                'invalid_visibility',
            )

    if 'theme_preference' in payload:
        theme = payload['theme_preference']
        if theme not in THEME_CHOICES:
            return _api_error(
                f'theme_preference must be one of: {", ".join(THEME_CHOICES)}',
                400,
                'invalid_theme',
            )

    if 'motion_preference' in payload:
        motion = payload['motion_preference']
        if motion not in MOTION_CHOICES:
            return _api_error(
                f'motion_preference must be one of: {", ".join(MOTION_CHOICES)}',
                400,
                'invalid_motion',
            )

    if 'zorp_sound' in payload:
        # `chatter` exists in code (E9 D7) but is not offered: rejected here like any junk value.
        if payload['zorp_sound'] not in ZORP_SOUND_CHOICES:
            return _api_error(
                f'zorp_sound must be one of: {", ".join(ZORP_SOUND_CHOICES)}',
                400,
                'invalid_zorp_sound',
            )

    if 'celebration_mode' in payload and payload['celebration_mode'] not in CELEBRATION_MODES:
        return _api_error(
            f'celebration_mode must be one of: {", ".join(CELEBRATION_MODES)}',
            400,
            'invalid_celebration_mode',
        )

    bool_fields = (
        'perfect_as_card',
        'show_member_since',
        'show_last_topic',
        'show_last_activity',
        'show_lesson_progress',
        'show_quiz_stats',
        'show_shared_questions',
        'auto_share_quiz',
        'auto_share_lesson',
        'show_study_streak',
        'show_milestones',
        'email_weekly_digest',
        'show_accuracy_leaderboard',
        'sound_enabled',
    )
    for field in bool_fields:
        if field in payload and not isinstance(payload[field], bool):
            return _api_error(f'{field} must be a boolean', 400, 'invalid_field')

    if 'avatar' in payload and payload['avatar'] is not None and not isinstance(payload['avatar'], dict):
        return _api_error('avatar must be an object', 400, 'invalid_field')

    outfit_patch = None
    wants_outfit = 'zorp_outfit' in payload
    if wants_outfit:
        if payload['zorp_outfit'] is not None and not isinstance(payload['zorp_outfit'], dict):
            return _api_error('zorp_outfit must be an object or null', 400, 'invalid_outfit')
        outfit_patch = payload['zorp_outfit']

    guide_patch = None
    if 'guide' in payload:
        guide_patch, guide_err = validate_guide_patch(payload['guide'])
        if guide_err:
            return _api_error(guide_err, 400, 'invalid_field')

    avatar_keys = ('avatar', 'avatar_face', 'avatar_bg', 'avatar_extra')
    wants_avatar = any(key in payload for key in avatar_keys)

    with get_db() as conn:
        current = _settings_to_json(get_profile_settings(conn, current_user.id))
        if wants_outfit:
            # validated against the catalogue and this pupil's badges before anything is written (the whole PATCH is refused)
            if outfit_patch is None:
                clean = None
            else:
                clean, outfit_err = zorp_wardrobe.validate_outfit(conn, current_user.id, outfit_patch)
                if outfit_err:
                    return _api_error(outfit_err[0], 400, outfit_err[1])
        if wants_avatar:
            previous_avatar = current.get('avatar')
            current['avatar'] = _save_avatar_for_user(
                conn,
                current_user.id,
                _avatar_from_request_data(payload, previous_avatar),
                previous=previous_avatar,
            )
        for key in avatar_keys:
            payload.pop(key, None)
        payload.pop('guide', None)
        payload.pop('zorp_outfit', None)
        current.pop('zorp_outfit', None)
        current.update(payload)
        if guide_patch is not None:
            current['guide'] = guide_patch
        else:
            current.pop('guide', None)
        try:
            update_profile_settings(conn, current_user.id, current)
        except ValueError as err:
            return _api_error(str(err), 400, 'invalid_field')
        if wants_outfit:
            zorp_wardrobe.save_outfit(conn, current_user.id, clean)
        settings = _settings_to_json(get_profile_settings(conn, current_user.id))

    return jsonify({'ok': True, 'settings': settings})


@app.post('/api/v1/me/tour/complete')
@login_required
def api_v1_tour_complete():
    """E10 phase 6: the app tour was finished; award the Pathfinder badge once. It reaches the pupil through the ordinary badge
    delivery (new_milestones in this answer, played by celebrate.js). E10 review fix 8: only after the server has recorded that
    the tour reached its end (POST /api/v1/me/tour/reached-end); "Not now" (tours.app) or an unfinished run earns nothing."""
    with get_db() as conn:
        if not guide_tour_finished(conn, current_user.id):
            return jsonify({'ok': True, 'awarded': False})
        awarded = award_tour_badge(conn, current_user.id)
    if awarded:
        _note_new_milestones(current_user.id, [MILESTONE_TOUR])
    return jsonify({'ok': True, 'awarded': awarded})


@app.post('/api/v1/me/tour/reached-end')
@login_required
def api_v1_tour_reached_end():
    """E10 review fix 8: the tour's last step is on screen. The client saves the guide state first, and the server records the
    finish only when that saved run is the app tour on its last page (models.social.mark_tour_finished)."""
    with get_db() as conn:
        recorded = mark_tour_finished(conn, current_user.id)
    return jsonify({'ok': True, 'recorded': recorded})


AUTH_REGISTER_DAILY_LIMIT = 10
AUTH_LOGIN_DAILY_LIMIT = 30


@app.post('/api/v1/auth/register')
def api_v1_auth_register():
    _clear_pending_celebrations()   # E10 review fix 1: a new account never inherits a browser's pending moments
    allowed, _remaining = _auth_rate_limit('register', AUTH_REGISTER_DAILY_LIMIT)
    if not allowed:
        return _api_error('Too many registration attempts today', 429, 'rate_limited')

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')

    email = payload.get('email', '')
    handle = payload.get('handle', '')
    password = payload.get('password', '')
    age_confirm = payload.get('age_confirm')
    label = payload.get('label', '')

    errors = {}
    for field, validator, value in (
        ('email', validate_email, email),
        ('handle', validate_handle, handle),
        ('password', validate_password, password),
    ):
        msg = validator(value)
        if msg:
            errors[field] = msg
    if age_confirm is not True:
        errors['age_confirm'] = 'You must confirm you are 13 or older (age_confirm: true).'
    if errors:
        return jsonify({'ok': False, 'error': 'Validation failed', 'code': 'validation_error', 'fields': errors}), 400

    email = normalize_email(email)
    handle = normalize_handle(handle)
    with get_db() as conn:
        reserved_msg = validate_handle(handle, conn)
        if reserved_msg:
            return jsonify({
                'ok': False,
                'error': 'Validation failed',
                'code': 'validation_error',
                'fields': {'handle': reserved_msg},
            }), 400
        if User.get_by_email(conn, email) or User.get_by_handle(conn, handle):
            # Same response for email/handle conflicts (no account enumeration).
            return _api_error(
                'Could not create that account. Try a different email or handle.',
                409,
                'account_conflict',
            )
        user = User.create(conn, email, handle, password)
        ensure_user_profile(conn, user.id)
        apply_new_account_defaults(conn, user.id)   # E10: sounds on for a new account
        raw = create_email_verification_token(conn, user.id)
        _send_verify_email(user, raw)
        token = _issue_api_token(conn, user, label=label or 'Registration')

    return jsonify({'ok': True, 'token': token, 'user': _serialize_auth_user(user)}), 201


@app.post('/api/v1/auth/login')
def api_v1_auth_login():
    _clear_pending_celebrations()   # E10 review fix 1
    allowed, _remaining = _auth_rate_limit('login', AUTH_LOGIN_DAILY_LIMIT)
    if not allowed:
        return _api_error('Too many login attempts today', 429, 'rate_limited')

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')

    email = normalize_email(payload.get('email', ''))
    password = payload.get('password', '')
    label = payload.get('label', '')
    if not email or not password:
        return _api_error('email and password are required', 400, 'missing_fields')

    with get_db() as conn:
        user = User.get_by_email(conn, email)
        from werkzeug.security import check_password_hash
        dummy_hash = (
            'scrypt:32768:8:1$dummy$0123456789abcdef0123456789abcdef'
            '0123456789abcdef0123456789abcdef'
        )
        if not user or is_bot_user(user) or not user.is_active:
            check_password_hash(dummy_hash, password or 'x')
            return _api_error('Invalid email or password', 401, 'invalid_credentials')
        if is_login_locked(conn, user.id):
            check_password_hash(dummy_hash, password or 'x')
            return _api_error('Invalid email or password', 401, 'invalid_credentials')
        if not user.check_password(password):
            record_login_failure(conn, user.id)
            return _api_error('Invalid email or password', 401, 'invalid_credentials')
        clear_login_failures(conn, user.id)
        token = _issue_api_token(conn, user, label=label or 'Login')

    return jsonify({'ok': True, 'token': token, 'user': _serialize_auth_user(user)})


@app.post('/api/v1/auth/logout')
def api_v1_auth_logout():
    _clear_pending_celebrations()   # E10 review fix 1
    raw = _extract_bearer_token()
    if not raw:
        return _api_error('Authorization Bearer token required', 401, 'auth_required')
    with get_db() as conn:
        if revoke_token_by_raw(conn, raw):
            return jsonify({'ok': True})
    return _api_error('Invalid or expired token', 401, 'invalid_token')


@app.get('/api/v1/auth/me')
@login_required
def api_v1_auth_me():
    return jsonify({'ok': True, 'user': _serialize_auth_user(current_user)})


@app.get('/api/v1/me/teacher')
@login_required
def api_v1_me_teacher():
    with get_db() as conn:
        status = serialize_teacher_status(conn, current_user.id)
    return jsonify({'ok': True, **status})


@app.post('/api/v1/me/teacher/enable')
@login_required
def api_v1_me_teacher_enable():
    with get_db() as conn:
        enable_teacher(conn, current_user.id)
        status = serialize_teacher_status(conn, current_user.id)
    return jsonify({'ok': True, **status})


@app.get('/api/v1/teacher/classes')
@login_required
def api_v1_teacher_list_classes():
    include_archived = request.args.get('include_archived', '1') not in ('0', 'false', 'False')
    with get_db() as conn:
        if not teacher_is_enabled(conn, current_user.id):
            return _api_error('Enable teacher mode first', 403, 'teacher_required')
        rows = list_classes_for_teacher(
            conn, current_user.id, include_archived=include_archived
        )
    return jsonify({
        'ok': True,
        'classes': [serialize_class(row) for row in rows],
        'active_member_cap': CLASS_ACTIVE_MEMBER_CAP,
    })


@app.post('/api/v1/teacher/classes')
@login_required
def api_v1_teacher_create_class():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')
    if payload.get('org_id') not in (None, ''):
        return _api_error('org_id is not accepted in this track', 400, 'invalid_field')
    try:
        with get_db() as conn:
            row = create_class(
                conn,
                current_user.id,
                payload.get('name'),
                payload.get('level'),
                payload.get('subject'),
            )
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({'ok': True, 'class': serialize_class(row)}), 201


@app.get('/api/v1/teacher/classes/<int:class_id>')
@login_required
def api_v1_teacher_get_class(class_id):
    with get_db() as conn:
        if not teacher_owns_class(conn, current_user.id, class_id):
            return _api_error('Class not found', 404, 'not_found')
        row = get_class_for_teacher(conn, current_user.id, class_id)
    return jsonify({'ok': True, 'class': serialize_class(row)})


@app.post('/api/v1/teacher/classes/<int:class_id>/rotate-code')
@login_required
def api_v1_teacher_rotate_code(class_id):
    try:
        with get_db() as conn:
            row = rotate_join_code(conn, current_user.id, class_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({'ok': True, 'class': serialize_class(row)})


@app.post('/api/v1/teacher/classes/<int:class_id>/archive')
@login_required
def api_v1_teacher_archive_class(class_id):
    try:
        with get_db() as conn:
            row = archive_class(conn, current_user.id, class_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({'ok': True, 'class': serialize_class(row)})


@app.get('/api/v1/teacher/classes/<int:class_id>/roster')
@login_required
def api_v1_teacher_class_roster(class_id):
    with get_db() as conn:
        if not teacher_owns_class(conn, current_user.id, class_id):
            return _api_error('Class not found', 404, 'not_found')
        row = get_class_for_teacher(conn, current_user.id, class_id)
        roster = enrich_roster(conn, list_roster(conn, current_user.id, class_id))
        aggregates = class_aggregates(conn, current_user.id, class_id)
        pending_invites = list_pending_invites_for_class(conn, current_user.id, class_id)
    members = [serialize_roster_member(item) for item in roster]
    payload = serialize_class(row)
    payload['active_member_count'] = len(members)
    return jsonify({
        'ok': True,
        'class': payload,
        'roster': members,
        'pending_invites': [serialize_invite(item) for item in pending_invites],
        'aggregates': aggregates,
    })


@app.get('/api/v1/teacher/classes/<int:class_id>/progress')
@login_required
def api_v1_teacher_class_progress(class_id):
    try:
        with get_db() as conn:
            if not teacher_owns_class(conn, current_user.id, class_id):
                return _api_error('Class not found', 404, 'not_found')
            row = get_class_for_teacher(conn, current_user.id, class_id)
            aggregates = class_aggregates(conn, current_user.id, class_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({
        'ok': True,
        'class': serialize_class(row),
        'aggregates': aggregates,
    })


@app.get('/api/v1/teacher/classes/<int:class_id>/students/<int:student_id>/progress')
@login_required
def api_v1_teacher_student_progress(class_id, student_id):
    try:
        with get_db() as conn:
            progress = student_progress(conn, current_user.id, class_id, student_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({'ok': True, 'progress': progress})


@app.post('/api/v1/teacher/classes/<int:class_id>/members/<int:student_id>/remove')
@login_required
def api_v1_teacher_remove_member(class_id, student_id):
    try:
        with get_db() as conn:
            membership = remove_student(conn, current_user.id, class_id, student_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({'ok': True, 'membership': {
        'student_id': membership['student_id'],
        'status': membership['status'],
        'removed_at': membership.get('removed_at'),
    }})


@app.get('/api/v1/teacher/classes/<int:class_id>/invites')
@login_required
def api_v1_teacher_list_invites(class_id):
    try:
        with get_db() as conn:
            rows = list_pending_invites_for_class(conn, current_user.id, class_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({
        'ok': True,
        'invites': [serialize_invite(row) for row in rows],
    })


@app.post('/api/v1/teacher/classes/<int:class_id>/invites')
@login_required
def api_v1_teacher_create_invite(class_id):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')
    try:
        with get_db() as conn:
            if not teacher_owns_class(conn, current_user.id, class_id):
                return _api_error('Class not found', 404, 'not_found')
            target = _invite_target_user(conn, payload.get('handle'))
            invite = invite_student(conn, current_user.id, class_id, target.id)
            klass = get_class_for_teacher(conn, current_user.id, class_id)
            _notify_class_invite(
                conn, target.id, current_user.handle, invite['id'], klass['name'],
            )
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({'ok': True, 'invite': serialize_invite(invite)}), 201


@app.post('/api/v1/teacher/classes/<int:class_id>/invites/<int:invite_id>/cancel')
@login_required
def api_v1_teacher_cancel_invite(class_id, invite_id):
    try:
        with get_db() as conn:
            cancel_invite(conn, current_user.id, class_id, invite_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({'ok': True})


@app.get('/api/v1/teacher/classes/<int:class_id>/audit')
@login_required
def api_v1_teacher_class_audit(class_id):
    try:
        with get_db() as conn:
            events = list_class_audit(conn, current_user.id, class_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({
        'ok': True,
        'events': [serialize_audit_event(row) for row in events],
    })


@app.get('/api/v1/teacher/classes/<int:class_id>/roster.csv')
@login_required
def api_v1_teacher_roster_csv(class_id):
    try:
        with get_db() as conn:
            filename, body = roster_csv(conn, current_user.id, class_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return _class_csv_response(filename, body)


@app.get('/api/v1/teacher/classes/<int:class_id>/assignments.csv')
@login_required
def api_v1_teacher_assignments_csv(class_id):
    try:
        with get_db() as conn:
            filename, body = assignments_csv(conn, current_user.id, class_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return _class_csv_response(filename, body)


@app.get('/api/v1/teacher/classes/<int:class_id>/assignments')
@login_required
def api_v1_teacher_list_assignments(class_id):
    try:
        with get_db() as conn:
            if not teacher_owns_class(conn, current_user.id, class_id):
                return _api_error('Class not found', 404, 'not_found')
            rows = list_assignments_for_teacher(conn, current_user.id, class_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({
        'ok': True,
        'assignments': [serialize_assignment_summary(row) for row in rows],
    })


@app.post('/api/v1/teacher/classes/<int:class_id>/assignments')
@login_required
def api_v1_teacher_create_assignment(class_id):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')
    try:
        with get_db() as conn:
            if not teacher_owns_class(conn, current_user.id, class_id):
                return _api_error('Class not found', 404, 'not_found')
            if _json_flag(payload, 'preview'):
                preview = _teacher_preview_assignment(
                    conn, current_user.id, class_id, payload,
                )
                return jsonify({'ok': True, 'preview': serialize_preview(preview)})
            assignment = _teacher_create_assignment(
                conn, current_user.id, class_id, payload,
            )
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({
        'ok': True,
        'assignment': serialize_teacher_assignment(assignment),
    }), 201


@app.get('/api/v1/teacher/classes/<int:class_id>/assignments/<int:assignment_id>')
@login_required
def api_v1_teacher_get_assignment(class_id, assignment_id):
    try:
        with get_db() as conn:
            if not teacher_owns_class(conn, current_user.id, class_id):
                return _api_error('Class not found', 404, 'not_found')
            assignment = get_assignment_for_teacher(
                conn, current_user.id, class_id, assignment_id,
            )
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({
        'ok': True,
        'assignment': serialize_teacher_assignment(assignment),
    })


@app.get('/api/v1/me/classes')
@login_required
def api_v1_me_classes():
    with get_db() as conn:
        rows = list_classes_for_student(conn, current_user.id)
        invites = list_pending_invites_for_student(conn, current_user.id)
    return jsonify({
        'ok': True,
        'classes': [serialize_student_class(row) for row in rows],
        'invites': [serialize_invite(row, for_student=True) for row in invites],
        **disclosure_payload(),
    })


@app.post('/api/v1/me/classes/join')
@login_required
def api_v1_me_classes_join():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')
    try:
        with get_db() as conn:
            membership = join_class(
                conn,
                current_user.id,
                payload.get('code'),
                disclosed=_json_flag(payload, 'disclosed'),
            )
            rows = list_classes_for_student(conn, current_user.id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    joined = next(
        (serialize_student_class(row) for row in rows if row['id'] == membership['class_id']),
        None,
    )
    return jsonify({'ok': True, 'class': joined, **disclosure_payload()}), 201


@app.get('/api/v1/me/class-invites')
@login_required
def api_v1_me_class_invites():
    with get_db() as conn:
        rows = list_pending_invites_for_student(conn, current_user.id)
    return jsonify({
        'ok': True,
        'invites': [serialize_invite(row, for_student=True) for row in rows],
        **disclosure_payload(),
    })


@app.post('/api/v1/me/class-invites/<int:invite_id>/accept')
@login_required
def api_v1_me_class_invite_accept(invite_id):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')
    try:
        with get_db() as conn:
            membership = accept_invite(
                conn,
                current_user.id,
                invite_id,
                disclosed=_json_flag(payload, 'disclosed'),
            )
            mark_class_invite_notifications_read(conn, current_user.id, invite_id)
            rows = list_classes_for_student(conn, current_user.id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    joined = next(
        (serialize_student_class(row) for row in rows if row['id'] == membership['class_id']),
        None,
    )
    return jsonify({'ok': True, 'class': joined, **disclosure_payload()})


@app.post('/api/v1/me/class-invites/<int:invite_id>/decline')
@login_required
def api_v1_me_class_invite_decline(invite_id):
    try:
        with get_db() as conn:
            decline_invite(conn, current_user.id, invite_id)
            mark_class_invite_notifications_read(conn, current_user.id, invite_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({'ok': True})


@app.get('/api/v1/me/class-work')
@login_required
def api_v1_me_class_work():
    with get_db() as conn:
        rows = list_class_work_for_student(conn, current_user.id)
    return jsonify({
        'ok': True,
        'class_work': [serialize_student_work_list_item(row) for row in rows],
        'can_leave': False,
    })


@app.get('/api/v1/me/class-work/<int:assignment_id>')
@login_required
def api_v1_me_class_work_detail(assignment_id):
    try:
        with get_db() as conn:
            work = get_class_work_for_student(conn, current_user.id, assignment_id)
    except ValueError as exc:
        return _class_value_error_api(exc)
    return jsonify({'ok': True, 'class_work': serialize_student_work(work)})


@app.post('/api/v1/me/class-work/<int:assignment_id>/answer')
@login_required
def api_v1_me_class_work_answer(assignment_id):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')
    try:
        with get_db() as conn:
            work = submit_student_answer(
                conn,
                current_user.id,
                assignment_id,
                payload.get('index'),
                payload.get('user_answer'),
            )
    except ValueError as exc:
        return _class_value_error_api(exc)
    _record_set_work_answer(assignment_id, work)
    return jsonify({'ok': True, 'class_work': serialize_student_work(work)})


@app.get('/api/v1/auth/tokens')
@login_required
def api_v1_auth_list_tokens():
    with get_db() as conn:
        tokens = list_user_tokens(conn, current_user.id)
    current_id = getattr(g, 'api_token_id', None)
    return jsonify({
        'ok': True,
        'tokens': [
            {
                'id': item['id'],
                'label': item['label'],
                'created_at': item['created_at'],
                'last_used_at': item['last_used_at'],
                'expires_at': item['expires_at'],
                'is_current': item['id'] == current_id,
            }
            for item in tokens
        ],
    })


@app.delete('/api/v1/auth/tokens/<int:token_id>')
@login_required
def api_v1_auth_revoke_token(token_id):
    with get_db() as conn:
        cursor = conn.execute(
            'DELETE FROM api_tokens WHERE id = ? AND user_id = ?',
            (token_id, current_user.id),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return _api_error('Token not found', 404, 'not_found')
    return jsonify({'ok': True})


@app.post('/api/v1/auth/revoke-all')
@login_required
def api_v1_auth_revoke_all():
    payload = request.get_json(silent=True)
    keep_current = True
    if isinstance(payload, dict) and 'keep_current' in payload:
        if not isinstance(payload['keep_current'], bool):
            return _api_error('keep_current must be a boolean', 400, 'invalid_field')
        keep_current = payload['keep_current']

    except_id = getattr(g, 'api_token_id', None) if keep_current else None
    with get_db() as conn:
        revoke_all_tokens(conn, current_user.id, except_token_id=except_id)
    return jsonify({'ok': True})


@app.get('/api/v1/me/notifications')
@login_required
def api_v1_list_notifications():
    try:
        limit = min(max(int(request.args.get('limit', 20)), 1), 50)
    except (TypeError, ValueError):
        limit = 20
    before_id = request.args.get('before_id', type=int)
    with get_db() as conn:
        items = list_notifications(
            conn, current_user.id, limit=limit, before_id=before_id
        )
        unread = count_unread_notifications(conn, current_user.id)
    return jsonify({
        'ok': True,
        'unread_count': unread,
        'notifications': [
            _serialize_notification_item(
                item, conn=conn, viewer_id=current_user.id,
            )
            for item in items
        ],
        'next_before_id': items[-1]['id'] if items else None,
    })


@app.post('/api/v1/me/notifications/read')
@login_required
def api_v1_mark_notifications_read():
    payload = request.get_json(silent=True) or {}
    mark_all = bool(payload.get('all'))
    notification_id = payload.get('id')

    with get_db() as conn:
        if mark_all:
            mark_all_notifications_read(conn, current_user.id)
        elif notification_id is not None:
            if not mark_notification_read(conn, current_user.id, int(notification_id)):
                return _api_error('Notification not found', 404, 'not_found')
        else:
            return _api_error('Provide id or all: true', 400, 'invalid_payload')
        unread = count_unread_notifications(conn, current_user.id)

    return jsonify({'ok': True, 'unread_count': unread})


@app.get('/feed')
@login_required
def activity_feed():
    filter_name = normalize_feed_filter(request.args.get('filter', FEED_FILTER_ALL))
    items = _feed_items_for_viewer(current_user.id, filter_name)
    challenge = _qotd_challenge_for_viewer(current_user.id, filter_name)
    return render_template(
        'feed.html',
        filter=filter_name,
        items=items,
        qotd_challenge=challenge,
        feed_filters=(
            (FEED_FILTER_ALL, 'All'),
            (FEED_FILTER_LESSONS, 'Lessons'),
            (FEED_FILTER_QUIZZES, 'Quizzes'),
            (FEED_FILTER_SHARES, 'Shares'),
        ),
    )


@app.get('/api/v1/feed')
@login_required
def api_v1_feed():
    filter_name = normalize_feed_filter(request.args.get('filter', FEED_FILTER_ALL))
    try:
        limit = min(max(int(request.args.get('limit', 50)), 1), 100)
    except (TypeError, ValueError):
        limit = 50
    before_id = request.args.get('before_id', type=int)
    items = _feed_items_for_viewer(
        current_user.id, filter_name, limit=limit, before_id=before_id
    )
    return jsonify({
        'ok': True,
        'filter': filter_name,
        'items': items,
        'qotd_challenge': _qotd_challenge_for_viewer(
            current_user.id, filter_name, before_id
        ),
        'next_before_id': items[-1]['id'] if items else None,
    })


def _buddy_action_url(item, prompt):
    kind = item.get('action_kind') or prompt.get('action_kind')
    level = item.get('level') or prompt.get('level')
    subject = item.get('subject') or prompt.get('subject')
    topic = item.get('topic') or prompt.get('topic')
    if kind == 'milestone':
        return url_for('profile') + '#milestones'
    if kind == 'challenge':
        handle = item.get('friend_handle') or prompt.get('friend_handle')
        if handle:
            return url_for('public_profile', handle=handle)
        return url_for('challenges_list')
    if kind == 'qotd':
        return url_for('qotd_page')
    if kind == 'topics':
        return url_for('topics_index')
    if kind == 'generate_mcq' and level and topic:
        return url_for(
            'index',
            level=level,
            subject=subject,
            topic=topic,
            mode='mcq',
        )
    if kind == 'lesson_quiz' and level and topic:
        if not _lesson_quiz_available(level, subject, topic):
            return None
        return url_for('lesson_mcq_quiz', level=level, subject=subject, topic=topic)
    if kind == 'topic' and level and topic:
        return url_for('topic_page', level=level, subject=subject, topic=topic)
    return url_for('topics_index')


def _serialize_buddy_prompt(prompt):
    if not prompt:
        return None
    raw_actions = prompt.get('actions')
    if not raw_actions:
        raw_actions = [{
            'kind': 'link',
            'action_kind': prompt.get('action_kind'),
            'label': prompt.get('action_label') or 'Open',
            'level': prompt.get('level'),
            'subject': prompt.get('subject'),
            'topic': prompt.get('topic'),
        }]
    actions = []
    for item in raw_actions:
        kind = item.get('kind') or 'link'
        label = item.get('label') or 'Open'
        if kind == 'stay':
            actions.append({'kind': 'stay', 'label': label})
            continue
        url = _buddy_action_url(item, prompt)
        if not url:
            continue
        actions.append({
            'kind': 'link',
            'label': label,
            'url': url,
        })
    first_link = next((item for item in actions if item.get('url')), None)
    fallback_url = _buddy_action_url(prompt, prompt) or url_for('topics_index')
    return {
        'type': prompt.get('type'),
        'message': prompt.get('message'),
        'detail': prompt.get('detail'),
        'face': prompt.get('face') or BUDDY_FACES.get(prompt.get('type'), '👾'),
        'action_url': (first_link or {}).get('url') or fallback_url,
        'action_label': (first_link or {}).get('label') or prompt.get('action_label') or 'Open',
        'actions': actions,
        'topic': prompt.get('topic'),
        'milestone_key': prompt.get('milestone_key'),
        'friend_handle': prompt.get('friend_handle'),
        'task_mark': prompt.get('task_mark'),
    }


@app.get('/api/v1/me/buddy')
@login_required
def api_v1_me_buddy():
    page = _buddy_page_from_request()
    current_level = current_subject = current_topic = None
    if page:
        current_level, current_subject, current_topic = page
    with get_db() as conn:
        prompt = build_buddy_prompt(
            conn,
            current_user.id,
            topic_label_fn=_topic_label,
            current_level=current_level,
            current_subject=current_subject,
            current_topic=current_topic,
        )
    serialized = _serialize_buddy_prompt(prompt)
    return jsonify({'ok': True, 'buddy': serialized})


@app.get('/leaderboard/friends')
@login_required
def friend_leaderboard_page():
    board = (request.args.get('board') or 'effort').strip().lower()
    if board not in ('effort', 'accuracy'):
        board = 'effort'
    with get_db() as conn:
        if board == 'accuracy':
            leaderboard = friend_accuracy_leaderboard(conn, current_user.id, days=7)
        else:
            leaderboard = friend_effort_leaderboard(conn, current_user.id, days=7)
    for item in leaderboard:
        item['profile_url'] = url_for('public_profile', handle=item['handle'])
    return render_template(
        'leaderboard_friends.html',
        leaderboard=leaderboard,
        period_days=7,
        board=board,
    )


@app.get('/api/v1/me/gamification')
@login_required
def api_v1_me_gamification():
    with get_db() as conn:
        streak = get_study_streak(conn, current_user.id)
        milestones = list_user_milestones(conn, current_user.id)
        recap = get_weekly_recap(conn, current_user.id)
        leaderboard = friend_effort_leaderboard(conn, current_user.id, days=7)
        accuracy_board = friend_accuracy_leaderboard(conn, current_user.id, days=7)
        buddy_recap = buddy_weekly_recap(conn, current_user.id)
        qotd_board = friend_qotd_leaderboard(conn, current_user.id)
        qotd_week_board = friend_qotd_week_leaderboard(conn, current_user.id)
    if recap.get('best_quiz'):
        bq = recap['best_quiz']
        bq['topic_label'] = _topic_label(bq['level'], bq['subject'], bq['topic'])
    return jsonify({
        'ok': True,
        'study_streak': streak,
        'milestones': milestones,
        'weekly_recap': recap,
        'buddy_recap': buddy_recap,
        'friend_leaderboard': [
            {
                'rank': item['rank'],
                'handle': item['handle'],
                'score': item['score'],
                'is_viewer': item['is_viewer'],
                'avatar': parse_avatar(item.get('avatar')),
            }
            for item in leaderboard
        ],
        'friend_accuracy_leaderboard': [
            {
                'rank': item['rank'],
                'handle': item['handle'],
                'accuracy_pct': item['accuracy_pct'],
                'earned': item['earned'],
                'possible': item['possible'],
                'quiz_attempts': item['quiz_attempts'],
                'mcq_attempts': item['mcq_attempts'],
                'is_viewer': item['is_viewer'],
                'avatar': parse_avatar(item.get('avatar')),
            }
            for item in accuracy_board
        ],
        'qotd_leaderboard': qotd_board,
        'qotd_week_leaderboard': qotd_week_board,
    })


@app.get('/api/v1/me/weak-topics')
@login_required
def api_v1_me_weak_topics():
    try:
        limit = min(max(int(request.args.get('limit', 8)), 1), 20)
    except (TypeError, ValueError):
        limit = 8
    lookback_days = request.args.get('lookback_days', type=int)
    with get_db() as conn:
        weak_topics = _weak_topics_for_user(
            conn,
            current_user.id,
            limit=limit,
            lookback_days=lookback_days,
            external_urls=True,
        )
    return jsonify({'ok': True, 'weak_topics': weak_topics})


@app.get('/api/v1/me/revision-queue')
@login_required
def api_v1_me_revision_queue():
    try:
        limit = min(max(int(request.args.get('limit', DUE_TODAY_LIMIT)), 1), 20)
    except (TypeError, ValueError):
        limit = DUE_TODAY_LIMIT
    due_only = request.args.get('due_only', '1') not in ('0', 'false', 'False')
    with get_db() as conn:
        items = _revision_queue_for_user(
            conn,
            current_user.id,
            limit=limit,
            due_only=due_only,
            external_urls=True,
        )
    return jsonify({'ok': True, 'revision_queue': items})


def _revision_queue_topic_from_request():
    data = request.get_json(silent=True) or {}
    level = data.get('level')
    subject = data.get('subject')
    topic = data.get('topic')
    if not (level and subject and topic):
        return None
    return level, subject, topic


@app.post('/api/v1/me/revision-queue/dismiss')
@login_required
def api_v1_revision_queue_dismiss():
    parsed = _revision_queue_topic_from_request()
    if not parsed:
        return _api_error('level, subject and topic are required', 400, 'invalid_request')
    level, subject, topic = parsed
    with get_db() as conn:
        sync_revision_queue(conn, current_user.id)
        ok = dismiss_revision_item(conn, current_user.id, level, subject, topic)
    if not ok:
        return _api_error('Revision queue item not found', 404, 'not_found')
    return jsonify({'ok': True})


@app.post('/api/v1/me/revision-queue/complete')
@login_required
def api_v1_revision_queue_complete():
    parsed = _revision_queue_topic_from_request()
    if not parsed:
        return _api_error('level, subject and topic are required', 400, 'invalid_request')
    level, subject, topic = parsed
    with get_db() as conn:
        sync_revision_queue(conn, current_user.id)
        ok = complete_revision_item(conn, current_user.id, level, subject, topic)
    if not ok:
        return _api_error('Revision queue item not found', 404, 'not_found')
    return jsonify({'ok': True})


@app.post('/api/v1/me/reflections')
@login_required
def api_v1_create_reflection():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')

    level = (payload.get('level') or '').strip()
    subject = (payload.get('subject') or '').strip()
    topic = (payload.get('topic') or '').strip()
    source = (payload.get('source') or '').strip().lower()
    difficulty = (payload.get('difficulty') or 'foundational').strip() or 'foundational'
    prompt_type = payload.get('prompt_type')
    reflection_text = payload.get('reflection_text') or ''
    attempt_id = payload.get('attempt_id')

    if not (level and subject and topic):
        return _api_error('level, subject and topic are required', 400, 'missing_fields')
    if source not in ('check', 'mcq'):
        return _api_error('source must be check or mcq', 400, 'invalid_source')
    try:
        TOPICS[level][subject][topic]
    except KeyError:
        return _api_error('Invalid topic', 400, 'invalid_topic')

    if prompt_type is not None:
        normalized = str(prompt_type).strip().lower()
        if normalized and normalized not in REFLECTION_PROMPT_TYPES:
            return _api_error(
                f'prompt_type must be one of: {", ".join(sorted(REFLECTION_PROMPT_TYPES))}',
                400,
                'invalid_prompt_type',
            )
        prompt_type = normalized or None

    if attempt_id is not None:
        try:
            attempt_id = int(attempt_id)
        except (TypeError, ValueError):
            return _api_error('attempt_id must be an integer', 400, 'invalid_attempt_id')

    try:
        with get_db() as conn:
            reflection_id = save_reflection(
                conn,
                current_user.id,
                level,
                subject,
                topic,
                source=source,
                difficulty=difficulty,
                prompt_type=prompt_type,
                reflection_text=reflection_text,
                attempt_id=attempt_id,
            )
            item = get_reflection(conn, current_user.id, reflection_id)
    except ValueError as exc:
        code = str(exc)
        if code == 'empty_reflection':
            return _api_error(
                'prompt_type or reflection_text is required',
                400,
                'empty_reflection',
            )
        if code == 'reflection_too_long':
            return _api_error(
                f'reflection_text must be at most {MAX_REFLECTION_TEXT} characters',
                400,
                'reflection_too_long',
            )
        if code == 'invalid_attempt_id':
            return _api_error('attempt_id not found', 404, 'not_found')
        return _api_error(code, 400, 'invalid_request')

    return jsonify({
        'ok': True,
        'reflection': _serialize_reflection(item, external_urls=True),
    }), 201


@app.get('/api/v1/me/reflections')
@login_required
def api_v1_list_reflections():
    try:
        limit = min(
            max(int(request.args.get('limit', REFLECTIONS_DEFAULT_LIMIT)), 1),
            REFLECTIONS_MAX_LIMIT,
        )
    except (TypeError, ValueError):
        limit = REFLECTIONS_DEFAULT_LIMIT
    before_id = request.args.get('before_id', type=int)
    topic = (request.args.get('topic') or '').strip() or None
    prompt_type = (request.args.get('prompt_type') or '').strip().lower() or None
    with get_db() as conn:
        items = list_reflections(
            conn,
            current_user.id,
            limit=limit,
            before_id=before_id,
            topic=topic,
            prompt_type=prompt_type,
        )
    serialized = [_serialize_reflection(item, external_urls=True) for item in items]
    return jsonify({
        'ok': True,
        'reflections': serialized,
        'next_before_id': serialized[-1]['id'] if serialized else None,
    })


@app.get('/api/v1/me/reflections/<int:reflection_id>')
@login_required
def api_v1_get_reflection(reflection_id):
    with get_db() as conn:
        item = get_reflection(conn, current_user.id, reflection_id)
    if not item:
        return _api_error('Reflection not found', 404, 'not_found')
    return jsonify({
        'ok': True,
        'reflection': _serialize_reflection(item, external_urls=True),
    })


@app.get('/api/v1/me/skill-gaps')
@login_required
def api_v1_me_skill_gaps():
    try:
        limit = min(max(int(request.args.get('limit', SKILL_GAPS_DEFAULT_LIMIT)), 1), 20)
    except (TypeError, ValueError):
        limit = SKILL_GAPS_DEFAULT_LIMIT
    lookback_days = request.args.get('lookback_days', type=int)
    if lookback_days is not None and lookback_days < 1:
        lookback_days = SKILL_GAPS_LOOKBACK_DAYS
    with get_db() as conn:
        skill_gaps = _skill_gaps_for_user(
            conn,
            current_user.id,
            limit=limit,
            lookback_days=lookback_days,
            external_urls=True,
        )
    return jsonify({'ok': True, 'skill_gaps': skill_gaps})


@app.get('/api/v1/me/revision-plan')
@login_required
def api_v1_get_revision_plan():
    with get_db() as conn:
        plan = _revision_plan_for_user(conn, current_user.id, external_urls=True)
    return jsonify({'ok': True, 'revision_plan': plan})


@app.put('/api/v1/me/revision-plan')
@login_required
def api_v1_put_revision_plan():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('JSON body required', 400, 'invalid_payload')

    level = (payload.get('level') or '').strip()
    subject = (payload.get('subject') or '').strip()
    exam_date = (payload.get('exam_date') or '').strip()
    if not (level and subject and exam_date):
        return _api_error('level, subject and exam_date are required', 400, 'missing_fields')
    try:
        TOPICS[level][subject]
    except KeyError:
        return _api_error('Invalid level or subject', 400, 'invalid_topic')

    try:
        with get_db() as conn:
            upsert_revision_plan_settings(
                conn,
                current_user.id,
                level,
                subject,
                exam_date,
            )
            plan = _revision_plan_for_user(conn, current_user.id, external_urls=True)
    except ValueError as exc:
        code = str(exc)
        if code == 'exam_date_past':
            return _api_error('exam_date must be today or in the future', 400, 'exam_date_past')
        if code == 'exam_date_too_far':
            return _api_error(
                f'exam_date must be within {MAX_EXAM_LEAD_DAYS} days',
                400,
                'exam_date_too_far',
            )
        if code == 'invalid_exam_date':
            return _api_error('exam_date must be YYYY-MM-DD', 400, 'invalid_exam_date')
        return _api_error(code, 400, 'invalid_request')

    return jsonify({'ok': True, 'revision_plan': plan})


@app.delete('/api/v1/me/revision-plan')
@login_required
def api_v1_delete_revision_plan():
    with get_db() as conn:
        delete_revision_plan_settings(conn, current_user.id)
    return jsonify({'ok': True})


@app.get('/api/v1/me/quiz-attempts')
@login_required
def api_v1_list_quiz_attempts():
    try:
        limit = min(max(int(request.args.get('limit', 20)), 1), 100)
    except (TypeError, ValueError):
        limit = 20
    before_id = request.args.get('before_id', type=int)
    with get_db() as conn:
        attempts = list_quiz_attempts(
            conn,
            current_user.id,
            limit=limit,
            before_id=before_id,
        )
    items = [
        _serialize_quiz_attempt_summary(item, external_urls=True)
        for item in attempts
    ]
    return jsonify({
        'ok': True,
        'quiz_attempts': items,
        'next_before_id': items[-1]['id'] if items else None,
    })


@app.get('/api/v1/me/quiz-attempts/<int:attempt_id>')
@login_required
def api_v1_get_quiz_attempt(attempt_id):
    with get_db() as conn:
        attempt = get_quiz_attempt(conn, current_user.id, attempt_id)
    if not attempt:
        return _api_error('Quiz attempt not found', 404, 'not_found')
    return jsonify({
        'ok': True,
        'quiz_attempt': _serialize_quiz_attempt_detail(attempt, external_urls=True),
    })


@app.get('/api/v1/me/mcq-attempts')
@login_required
def api_v1_list_mcq_attempts():
    try:
        limit = min(max(int(request.args.get('limit', 20)), 1), 100)
    except (TypeError, ValueError):
        limit = 20
    before_id = request.args.get('before_id', type=int)
    with get_db() as conn:
        attempts = list_generator_mcq_attempts_for_display(
            conn,
            current_user.id,
            limit=limit,
            before_id=before_id,
            raw_limit=max(limit * 20, 100),
        )
    items = [
        _serialize_mcq_attempt_summary(item, external_urls=True)
        for item in attempts
    ]
    return jsonify({
        'ok': True,
        'mcq_attempts': items,
        'next_before_id': items[-1]['id'] if items else None,
    })


@app.get('/api/v1/me/mcq-attempts/<int:attempt_id>')
@login_required
def api_v1_get_mcq_attempt(attempt_id):
    with get_db() as conn:
        attempt = get_generator_mcq_attempt(conn, current_user.id, attempt_id)
    if not attempt:
        return _api_error('MCQ attempt not found', 404, 'not_found')
    return jsonify({
        'ok': True,
        'mcq_attempt': _serialize_mcq_attempt_summary(attempt, external_urls=True),
    })


GENERATE_DAILY_LIMIT = 200
REPORT_DAILY_LIMIT = 20
SHARE_DAILY_LIMIT = 50
SUGGEST_DAILY_LIMIT = 50
QUICKTEST_DAILY_LIMIT = 30
OPTION_NOTE_PER_QUESTION_LIMIT = 40   # note requests per practice question, counted in the session cookie (docs/GCSE_MATHS_HINTS.md Phase 4)
LESSON_QUIZ_DAILY_LIMIT = 20
CHALLENGE_DAILY_LIMIT = 20
DIFFICULTIES = ('foundational', 'intermediate', 'difficult')


def _client_ip():
    forwarded = (request.headers.get('X-Forwarded-For') or '').split(',')[0].strip()
    return forwarded or (request.remote_addr or 'unknown')


def _client_ip_hash():
    return hashed_ip(app.secret_key, _client_ip())


def _api_rate_limit(action, limit):
    """Return (allowed, remaining) or abort with JSON error via tuple (False, 0)."""
    if _rate_limits_disabled():
        return True, limit
    if current_user.is_authenticated:
        bucket = f'{action}:user:{current_user.id}'
    else:
        bucket = f'{action}:ip:{_client_ip_hash()}'
    with get_db() as conn:
        allowed, remaining, _count = check_and_increment_rate_limit(conn, bucket, limit)
    return allowed, remaining


def _build_topics_catalog():
    levels = []
    for level in _TOPIC_LEVEL_ORDER:
        subjects_map = TOPICS.get(level) or {}
        subjects = []
        for subject in _TOPIC_SUBJECT_ORDER.get(level, tuple(subjects_map.keys())):
            topics_map = subjects_map.get(subject) or {}
            topics = []
            for slug, cfg in iter_topics(topics_map):
                has_variants = bool(cfg.get('variants_func'))
                modes = ['standard']
                if has_variants:
                    modes.append('mcq')
                if _lesson_quiz_available(level, subject, slug):
                    modes.append('lesson')
                topics.append({
                    'slug': slug,
                    'name': cfg['name'],
                    'url': f'/topic/{level}/{subject}/{slug}',
                    'order': cfg.get('order'),
                    'prereqs': list(cfg.get('prereqs') or ()),
                    'year': cfg.get('year'),
                    'unit_code': cfg.get('unit_code'),
                    'unit_name': cfg.get('unit_name'),
                    'syllabus_ref': cfg.get('syllabus_ref'),
                    'has_variants': has_variants,
                    'supports_lesson_mcq': topic_supports_lesson_mcq(cfg),
                    'supports_lesson_quiz': _lesson_quiz_available(level, subject, slug),
                    'modes': modes,
                    'difficulties': list(DIFFICULTIES),
                })
            subjects.append({
                'id': subject,
                'label': SUBJECT_LABELS.get(subject, subject.title()),
                'topics': topics,
            })
        levels.append({
            'id': level,
            'label': LEVEL_LABELS.get(level, level.title()),
            'subjects': subjects,
        })
    return levels


@app.get('/api/v1/health')
def api_v1_health():
    try:
        with get_db() as conn:
            conn.execute('SELECT 1').fetchone()
    except Exception:
        return jsonify({'ok': False, 'status': 'down'}), 503
    return jsonify({'ok': True, 'status': 'up'})


@app.get('/api/v1/topics/<level>/<subject>/<topic>/lesson')
def api_v1_lesson_content(level, subject, topic):
    topic = _resolve_topic_slug(level, subject, topic)
    if not _topic_path_valid(level, subject, topic):
        return _api_error('Topic not found', 404, 'topic_not_found')

    html = _render_lesson_html(level, subject, topic)
    if html is None:
        return _api_error('Lesson not available for this topic', 404, 'lesson_not_found')

    _track_topic_opened(level, subject, topic)
    meta = _lesson_api_metadata(level, subject, topic)
    return jsonify({'ok': True, 'lesson': {**meta, 'html': html}})


@app.post('/api/v1/quicktest/start')
def api_v1_quicktest_start():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')

    level = payload.get('level', 'gcse')
    subject = payload.get('subject', 'physics')
    topic = _resolve_topic_slug(level, subject, payload.get('topic', 'forces'))
    difficulty = payload.get('difficulty', 'foundational')

    if not _topic_path_valid(level, subject, topic):
        return _api_error('Topic not found', 404, 'topic_not_found')
    if difficulty not in DIFFICULTIES:
        return _api_error(
            f'difficulty must be one of: {", ".join(DIFFICULTIES)}',
            400,
            'invalid_difficulty',
        )
    mode = _normalize_generator_mode(
        level, subject, topic, payload.get('mode', 'standard'), difficulty=difficulty
    )
    if not can_access_difficulty(current_user, difficulty):
        return _api_error(
            'Difficult questions require a free account',
            403,
            'auth_required',
        )

    err, _remaining = _require_rate_limit('quicktest', QUICKTEST_DAILY_LIMIT, label='quick test')
    if err:
        return err

    try:
        problems, topic_config = build_quicktest_problems(
            level, subject, topic, mode, difficulty, TOPICS
        )
    except KeyError:
        return _api_error('Topic not found', 404, 'topic_not_found')

    owner_user_id = current_user.id if current_user.is_authenticated else None
    session_id = make_session_id(owner_user_id)
    data = {
        'problems': problems,
        'answers': [],
        'index': 0,
        'topic_name': topic_config.get('name', topic),
        'level': level,
        'subject': subject,
        'topic': topic,
        'difficulty': difficulty,
        'mode': mode,
        'owner_user_id': owner_user_id,
    }
    with get_db() as conn:
        save_quicktest_session(conn, session_id, data)

    summary = _quicktest_session_summary(data, session_id)
    first = _quicktest_question_payload(problems[0]) if problems else None
    return jsonify({'ok': True, **summary, 'problem': first}), 201


@app.get('/api/v1/quicktest/<session_id>/question')
def api_v1_quicktest_question(session_id):
    data, err = _get_quicktest_session_or_error(session_id)
    if err:
        return err

    problems = data.get('problems') or []
    idx = int(data.get('index', 0))
    if idx >= len(problems):
        return _api_error('Quick test finished — fetch results', 400, 'finished')

    problem = problems[idx]
    _sync_last_problem_payload(
        problem,
        level=data.get('level', 'gcse'),
        subject=data.get('subject', 'physics'),
        topic=data.get('topic', 'forces'),
        mode=data.get('mode', 'standard'),
        difficulty=data.get('difficulty', 'foundational'),
        source='quicktest',
    )
    summary = _quicktest_session_summary(data, session_id)
    return jsonify({
        'ok': True,
        **summary,
        'problem': _quicktest_question_payload(problem),
        'question_number': idx + 1,
    })


@app.post('/api/v1/quicktest/<session_id>/answer')
def api_v1_quicktest_answer(session_id):
    data, err = _get_quicktest_session_or_error(session_id)
    if err:
        return err

    problems = data.get('problems') or []
    idx = int(data.get('index', 0))
    if idx >= len(problems):
        return _api_error('Quick test already finished', 400, 'finished')

    payload = request.get_json(silent=True)
    if payload is not None and not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')

    user_answer = ''
    if isinstance(payload, dict):
        user_answer = (payload.get('user_answer') or '').strip().upper()[:1]

    problem = problems[idx]
    correct_answer = (problem.get('correct_answer') or '').strip().upper()[:1]
    is_mcq = bool(problem.get('options'))
    correct = bool(user_answer and correct_answer and user_answer == correct_answer)

    answers = list(data.get('answers') or [])
    answers.append({
        'question_number': idx + 1,
        'user_answer': user_answer,
        'correct_answer': correct_answer if is_mcq else None,
        'correct': correct if is_mcq else None,
    })
    data['answers'] = answers
    data['index'] = idx + 1

    with get_db() as conn:
        save_quicktest_session(conn, session_id, data)

    finished = data['index'] >= len(problems)
    response = {
        'ok': True,
        **_quicktest_session_summary(data, session_id),
        'was_correct': correct if is_mcq else None,
        'finished': finished,
    }
    if finished:
        response['results_url'] = url_for(
            'api_v1_quicktest_results', session_id=session_id, _external=False
        )
    return jsonify(response)


@app.get('/api/v1/quicktest/<session_id>/results')
def api_v1_quicktest_results(session_id):
    data, err = _get_quicktest_session_or_error(session_id)
    if err:
        return err

    problems = data.get('problems') or []
    idx = int(data.get('index', 0))
    if idx < len(problems):
        return _api_error('Quick test not finished yet', 400, 'not_finished')

    answers = data.get('answers') or []
    enriched = []
    mcq_score = 0
    mcq_total = 0
    for i, problem in enumerate(problems):
        entry = _quicktest_question_payload(problem, reveal=True)
        answer = answers[i] if i < len(answers) else {}
        entry['user_answer'] = answer.get('user_answer')
        if problem.get('options'):
            mcq_total += 1
            if answer.get('correct'):
                mcq_score += 1
        enriched.append(entry)

    total_marks = sum(int(p.get('marks') or 0) for p in problems)
    attempt_id = _finalize_quicktest_session(data)
    summary = _quicktest_results_summary(problems, answers)
    response = {
        'ok': True,
        **_quicktest_session_summary(data, session_id),
        'problems': enriched,
        'total_marks': total_marks,
        'mcq_score': mcq_score,
        'mcq_total': mcq_total,
        'graded_score': summary['graded_score'],
        'graded_total': summary['graded_total'],
    }
    if attempt_id:
        response['attempt_id'] = attempt_id
        response['attempt_url'] = url_for('view_quiz_attempt', attempt_id=attempt_id)
    return jsonify(response)


@app.post('/api/v1/lesson-quiz/start')
def api_v1_lesson_quiz_start():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')

    level = payload.get('level', 'gcse')
    subject = payload.get('subject', 'maths')
    topic = _resolve_topic_slug(level, subject, payload.get('topic', ''))

    if not _topic_path_valid(level, subject, topic):
        return _api_error('Topic not found', 404, 'topic_not_found')
    if not _lesson_quiz_available(level, subject, topic):
        return _api_error('Lesson quiz not available for this topic', 404, 'quiz_not_available')

    err, _remaining = _require_rate_limit(
        'lesson_quiz', LESSON_QUIZ_DAILY_LIMIT, label='lesson quiz'
    )
    if err:
        return err

    try:
        topic_config = TOPICS[level][subject][topic]
        problems = build_lesson_quiz(level, subject, topic, topic_config)
    except (KeyError, ValueError):
        return _api_error('Lesson quiz not available for this topic', 404, 'quiz_not_available')

    owner_user_id = current_user.id if current_user.is_authenticated else None
    session_id = make_lesson_quiz_session_id(owner_user_id)
    data = {
        'problems': problems,
        'answers': [],
        'index': 0,
        'topic_name': topic_config.get('name', topic),
        'level': level,
        'subject': subject,
        'topic': topic,
        'lesson_url': url_for('topic_page', level=level, subject=subject, topic=topic),
        'total': len(problems),
        'owner_user_id': owner_user_id,
        'kind': 'lesson_quiz',
    }
    with get_db() as conn:
        save_lesson_quiz_session(conn, session_id, data)

    summary = _lesson_quiz_session_summary(data, session_id)
    first = _lesson_quiz_question_payload(problems[0]) if problems else None
    return jsonify({'ok': True, **summary, 'problem': first}), 201


@app.get('/api/v1/lesson-quiz/<session_id>/question')
def api_v1_lesson_quiz_question(session_id):
    data, err = _get_lesson_quiz_session_or_error(session_id)
    if err:
        return err

    problems = data.get('problems') or []
    idx = int(data.get('index', 0))
    if idx >= len(problems):
        return _api_error('Lesson quiz finished — fetch results', 400, 'finished')

    return jsonify({
        'ok': True,
        **_lesson_quiz_session_summary(data, session_id),
        'problem': _lesson_quiz_question_payload(problems[idx]),
        'question_number': idx + 1,
    })


@app.post('/api/v1/lesson-quiz/<session_id>/answer')
def api_v1_lesson_quiz_answer(session_id):
    data, err = _get_lesson_quiz_session_or_error(session_id)
    if err:
        return err

    problems = data.get('problems') or []
    idx = int(data.get('index', 0))
    if idx >= len(problems):
        return _api_error('Lesson quiz already finished', 400, 'finished')

    payload = request.get_json(silent=True)
    if payload is not None and not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')

    user_answer = ''
    if isinstance(payload, dict):
        user_answer = payload.get('user_answer')

    problem = problems[idx]
    graded = grade_lesson_quiz_problem(problem, user_answer)
    user_answer = graded['user_answer']
    correct = graded['correct']

    answers = list(data.get('answers') or [])
    answers.append(user_answer)
    data['answers'] = answers
    data['index'] = idx + 1

    finished = data['index'] >= len(problems)
    attempt_id = None
    score = None
    if finished:
        score, attempt_id = _finalize_lesson_quiz_session(data, session_id)
    else:
        with get_db() as conn:
            save_lesson_quiz_session(conn, session_id, data)

    response = {
        'ok': True,
        **_lesson_quiz_session_summary(data, session_id),
        'was_correct': correct,
        'finished': finished,
    }
    if finished:
        response['score'] = score
        response['attempt_id'] = attempt_id
        if attempt_id is not None:
            response['attempt_url'] = url_for('view_quiz_attempt', attempt_id=attempt_id)
        response['results_url'] = url_for(
            'api_v1_lesson_quiz_results', session_id=session_id, _external=False
        )
    return jsonify(response)


@app.get('/api/v1/lesson-quiz/<session_id>/results')
def api_v1_lesson_quiz_results(session_id):
    data, err = _get_lesson_quiz_session_or_error(session_id)
    if err:
        return err

    problems = data.get('problems') or []
    idx = int(data.get('index', 0))
    if idx < len(problems):
        return _api_error('Lesson quiz not finished yet', 400, 'not_finished')

    answers = data.get('answers') or []
    score = data.get('score')
    if score is None:
        score = _lesson_quiz_score(problems, answers)

    enriched = []
    for i, problem in enumerate(problems):
        entry = _lesson_quiz_question_payload(problem, reveal=True)
        user_answer = _lesson_quiz_user_answer(answers, i)
        graded = grade_lesson_quiz_problem(problem, user_answer)
        entry['user_answer'] = user_answer
        entry['was_correct'] = graded['correct']
        entry['score'] = graded['score']
        entry['score_total'] = graded['score_total']
        if not graded['correct']:
            message = graded_message(
                problem, user_answer, level=data.get('level'), subject=data.get('subject'), topic=data.get('topic') or '',
            )
            if message:
                entry['hint_message'] = message
        enriched.append(entry)

    result = {
        'ok': True,
        **_lesson_quiz_session_summary(data, session_id),
        'score': score,
        'total': len(problems),
        'problems': enriched,
    }
    attempt_id = data.get('attempt_id')
    if attempt_id is not None:
        result['attempt_url'] = url_for('view_quiz_attempt', attempt_id=attempt_id)
    return jsonify(result)


@app.get('/api/v1/me/lesson-progress')
@login_required
def api_v1_list_lesson_progress():
    try:
        limit = min(max(int(request.args.get('limit', 20)), 1), 100)
    except (TypeError, ValueError):
        limit = 20
    with get_db() as conn:
        items = list_lesson_progress(conn, current_user.id, limit=limit)
    return jsonify({'ok': True, 'items': items})


@app.get('/api/v1/me/lesson-progress/<level>/<subject>/<topic>')
@login_required
def api_v1_get_lesson_progress(level, subject, topic):
    topic = _resolve_topic_slug(level, subject, topic)
    if not _topic_path_valid(level, subject, topic):
        return _api_error('Topic not found', 404, 'topic_not_found')
    with get_db() as conn:
        progress = get_lesson_progress(conn, current_user.id, level, subject, topic)
    return jsonify({'ok': True, 'progress': progress})


@app.post('/api/v1/me/lesson-progress')
@login_required
def api_v1_save_lesson_progress():
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')

    level = payload.get('level', '')
    subject = payload.get('subject', '')
    topic = _resolve_topic_slug(level, subject, payload.get('topic', ''))
    section_key = (payload.get('section_key') or '').strip()
    section_label = (payload.get('section_label') or '').strip()[:200]
    completed_keys = payload.get('completed_keys')
    if completed_keys is not None:
        if not isinstance(completed_keys, list):
            return _api_error('completed_keys must be a list', 400, 'invalid_field')
        completed_keys = [
            str(key).strip()[:80]
            for key in completed_keys
            if str(key).strip()
        ]
    step_total = _coerce_step_total(payload.get('step_total'))

    if not _topic_path_valid(level, subject, topic):
        return _api_error('Topic not found', 404, 'topic_not_found')
    if not section_key or len(section_key) > 80:
        return _api_error('Invalid section_key', 400, 'invalid_field')

    progress = _apply_lesson_progress_update(
        current_user.id,
        level,
        subject,
        topic,
        section_key,
        section_label,
        completed_keys=completed_keys,
        step_total=step_total,
    )
    return jsonify({'ok': True, 'progress': progress})


@app.delete('/api/v1/me/lesson-progress/<level>/<subject>/<topic>')
@login_required
def api_v1_clear_lesson_progress(level, subject, topic):
    topic = _resolve_topic_slug(level, subject, topic)
    if not _topic_path_valid(level, subject, topic):
        return _api_error('Topic not found', 404, 'topic_not_found')
    with get_db() as conn:
        clear_lesson_progress(conn, current_user.id, level, subject, topic)
    return jsonify({'ok': True})


@app.get('/api/v1/topics')
def api_v1_topics_catalog():
    return jsonify({'ok': True, 'levels': _build_topics_catalog()})


@app.post('/api/v1/problems/generate')
def api_v1_generate_problem():
    payload = request.get_json(silent=True) or {}
    level = (payload.get('level') or 'gcse').strip()
    subject = (payload.get('subject') or 'maths').strip()
    topic = _resolve_topic_slug(level, subject, (payload.get('topic') or '').strip())
    difficulty = (payload.get('difficulty') or 'foundational').strip()
    action = (payload.get('action') or 'start').strip().lower()

    if action not in ('start', 'next', 'reroll'):
        return _api_error('action must be start, next, or reroll', 400, 'invalid_action')
    if difficulty not in DIFFICULTIES:
        return _api_error(
            f'difficulty must be one of: {", ".join(DIFFICULTIES)}',
            400,
            'invalid_difficulty',
        )
    mode = _normalize_generator_mode(
        level,
        subject,
        topic,
        payload.get('mode') or 'standard',
        difficulty=difficulty,
    )
    if not _topic_path_valid(level, subject, topic):
        return _api_error('Topic not found', 404, 'topic_not_found')
    if not _generator_path_allowed(level, subject):
        return _api_error('Topic not in the live Practice catalogue', 404, 'topic_not_found')
    if not can_access_difficulty(current_user, difficulty):
        return _api_error(
            'Difficult questions require a free account',
            403,
            'difficulty_locked',
        )

    allowed, remaining = _api_rate_limit('generate', GENERATE_DAILY_LIMIT)
    if not allowed:
        return _api_error('Daily generate limit reached', 429, 'rate_limited')

    topic_config = TOPICS[level][subject][topic]
    user_id = current_user.id if current_user.is_authenticated else None
    meta = {
        'variant_name': None,
        'queue_position': 0,
        'queue_length': 0,
        'can_reroll': False,
    }

    try:
        if action == 'reroll':
            if not user_id and not session.get('problem_variant_name'):
                return _api_error('Nothing to reroll — generate a problem first', 400, 'no_variant')
            problem = _reroll_current_problem(
                topic_config, level, subject, topic, mode, difficulty, user_id=user_id
            )
            if problem is None:
                return _api_error('Could not reroll this question', 400, 'reroll_failed')
            queue_key = _selection_key(level, subject, topic, mode, difficulty)
            _queue, idx, variant_name = _load_queue_state(user_id, queue_key)
            meta = {
                'variant_name': variant_name,
                'queue_position': (idx + 1) if _queue else 0,
                'queue_length': len(_queue) if _queue else 0,
                'can_reroll': _can_reroll_variant(
                    topic_config, mode, difficulty, variant_name
                ),
            }
        elif topic_config.get('variants_func'):
            problem, meta = _generate_queued_problem(
                topic_config,
                level,
                subject,
                topic,
                mode,
                difficulty,
                action,
                user_id=user_id,
            )
        else:
            problem = topic_config['func'](difficulty, mode)
    except Exception:
        return _api_error('Could not generate problem', 500, 'generate_failed')

    if problem is None:
        return _api_error('Could not generate problem', 500, 'generate_failed')

    if user_id:
        session['last_problem_payload'] = {
            'level': level,
            'subject': subject,
            'topic': topic,
            'mode': mode,
            'difficulty': difficulty,
            'variant_name': meta.get('variant_name') or problem.get('variant_name'),
            'problem': problem,
        }
        session.modified = True
        _track_question_generated(level, subject, topic, difficulty)

    client = _problem_client_payload(problem)
    client['difficulty'] = difficulty
    client['level'] = level
    client['subject'] = subject
    client['topic'] = topic
    client['mode'] = mode
    client['topic_label'] = _topic_label(level, subject, topic)

    return jsonify({
        'ok': True,
        'problem': client,
        'selection': meta,
        'rate_limit_remaining': remaining,
    })


@app.get('/api/v1/me/saved-problems')
@login_required
def api_v1_list_saved_problems():
    try:
        limit = min(max(int(request.args.get('limit', 50)), 1), 100)
    except (TypeError, ValueError):
        limit = 50
    with get_db() as conn:
        saved = list_saved_problems(conn, current_user.id, limit=limit)
    items = []
    for item in saved:
        items.append({
            'id': item['id'],
            'level': item['level'],
            'subject': item['subject'],
            'topic': item['topic'],
            'topic_label': _topic_label(item['level'], item['subject'], item['topic']),
            'mode': item['mode'],
            'difficulty': item['difficulty'],
            'created_at': item['created_at'],
            'problem': _problem_client_payload(item['problem']),
        })
    return jsonify({'ok': True, 'saved_problems': items})


@app.get('/api/v1/me/saved-problems/<int:saved_id>')
@login_required
def api_v1_get_saved_problem(saved_id):
    with get_db() as conn:
        saved = get_saved_problem(conn, current_user.id, saved_id)
    if not saved:
        return _api_error('Saved question not found', 404, 'not_found')
    return jsonify({
        'ok': True,
        'saved_problem': {
            'id': saved['id'],
            'level': saved['level'],
            'subject': saved['subject'],
            'topic': saved['topic'],
            'topic_label': _topic_label(saved['level'], saved['subject'], saved['topic']),
            'mode': saved['mode'],
            'difficulty': saved['difficulty'],
            'created_at': saved['created_at'],
            'problem': _problem_client_payload(saved['problem']),
        },
    })


@app.post('/api/v1/me/saved-problems')
@login_required
def api_v1_save_problem():
    # Only persist generator-produced problems from the server session (no client HTML).
    data = _problem_from_session_payload()
    if not data:
        return _api_error('Generate a question first, then save it', 400, 'no_problem')

    try:
        with get_db() as conn:
            saved_id = save_problem(
                conn,
                current_user.id,
                data['level'],
                data['subject'],
                data['topic'],
                data['mode'],
                data['difficulty'],
                data['problem'],
            )
    except ValueError:
        return _api_error('Saved question limit reached (200)', 400, 'saved_limit')

    return jsonify({
        'ok': True,
        'saved_id': saved_id,
        'url': url_for('view_saved_problem', saved_id=saved_id),
    })


@app.delete('/api/v1/me/saved-problems/<int:saved_id>')
@login_required
def api_v1_delete_saved_problem(saved_id):
    with get_db() as conn:
        deleted = delete_saved_problem(conn, current_user.id, saved_id)
    if not deleted:
        return _api_error('Saved question not found', 404, 'not_found')
    return jsonify({'ok': True})


@app.post('/api/v1/users/<handle>/block')
@login_required
def api_v1_block_user(handle):
    target = _resolve_active_user_by_handle(handle)
    if not target:
        return _api_error('User not found', 404, 'user_not_found')
    if target.id == current_user.id:
        return _api_error('You cannot block yourself', 400, 'self_block')
    with get_db() as conn:
        block_user(conn, current_user.id, target.id)
    return jsonify({'ok': True, 'handle': target.handle, 'blocked': True})


@app.delete('/api/v1/users/<handle>/block')
@login_required
def api_v1_unblock_user(handle):
    target = _resolve_active_user_by_handle(handle)
    if not target:
        return _api_error('User not found', 404, 'user_not_found')
    with get_db() as conn:
        unblock_user(conn, current_user.id, target.id)
    return jsonify({'ok': True, 'handle': target.handle, 'blocked': False})


@app.get('/api/v1/me/blocks')
@login_required
def api_v1_list_blocks():
    with get_db() as conn:
        blocked = list_blocked_users(conn, current_user.id)
    return jsonify({
        'ok': True,
        'blocked': [
            {'handle': item['handle'], 'blocked_at': item['blocked_at']}
            for item in blocked
        ],
    })


@app.post('/api/v1/users/<handle>/report')
@login_required
def api_v1_report_user(handle):
    target = _resolve_active_user_by_handle(handle)
    if not target:
        return _api_error('User not found', 404, 'user_not_found')
    if target.id == current_user.id:
        return _api_error('You cannot report yourself', 400, 'self_report')

    allowed, remaining = _api_rate_limit('report', REPORT_DAILY_LIMIT)
    if not allowed:
        return _api_error('Daily report limit reached', 429, 'rate_limited')

    payload = request.get_json(silent=True) or {}
    report_type = (payload.get('report_type') or 'other').strip().lower()
    if report_type not in REPORT_TYPES:
        return _api_error(
            f'report_type must be one of: {", ".join(sorted(REPORT_TYPES))}',
            400,
            'invalid_report_type',
        )
    note = (payload.get('note') or '').strip()
    context = payload.get('context') if isinstance(payload.get('context'), dict) else {}

    with get_db() as conn:
        report_id = create_report(
            conn,
            current_user.id,
            reported_user_id=target.id,
            report_type=report_type,
            note=note,
            context=context,
        )
    return jsonify({
        'ok': True,
        'report_id': report_id,
        'rate_limit_remaining': remaining,
    })


@app.route('/saved-problems')
@login_required
def saved_problems_index():
    with get_db() as conn:
        saved = list_saved_problems(conn, current_user.id, limit=100)
    for item in saved:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])
    return render_template('saved_problems.html', saved_problems=saved)


@app.route('/saved-problems/<int:saved_id>')
@login_required
def view_saved_problem(saved_id):
    with get_db() as conn:
        saved = get_saved_problem(conn, current_user.id, saved_id)
    if not saved:
        return 'Saved question not found', 404
    problem = saved['problem']
    _sync_last_problem_payload(
        problem,
        level=saved['level'],
        subject=saved['subject'],
        topic=saved['topic'],
        mode=normalize_mode(saved['mode']),
        difficulty=saved['difficulty'],
    )
    can_reroll_variant = False
    try:
        topic_config = TOPICS[saved['level']][saved['subject']][saved['topic']]
        can_reroll_variant = _can_reroll_variant(
            topic_config,
            normalize_mode(saved['mode']),
            saved['difficulty'],
            problem.get('variant_name'),
        )
    except KeyError:
        can_reroll_variant = False
    return render_template(
        'saved_problem.html',
        saved=saved,
        problem=problem,
        topic_label=_topic_label(saved['level'], saved['subject'], saved['topic']),
        can_reroll_variant=can_reroll_variant,
    )


@app.post('/saved-problems/save')
@login_required
def save_problem_route():
    wants_json = _wants_json_response()

    if not _validate_csrf(request.form.get('csrf_token')):
        message = 'Your session expired. Please try again.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 403
        flash_for('index', message, 'error')
        return redirect(url_for('index'))

    payload = session.get('last_problem_payload')
    if not payload or not isinstance(payload.get('problem'), dict):
        message = 'Generate a question first, then save it.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 400
        flash_for('index', message, 'error')
        return redirect(url_for('index'))

    level = payload['level']
    subject = payload['subject']
    topic = payload['topic']
    mode = normalize_mode(payload.get('mode', 'standard'))
    difficulty = payload.get('difficulty', 'foundational')
    problem = dict(payload['problem'])
    variant_name = payload.get('variant_name') or problem.get('variant_name')
    if variant_name:
        problem['variant_name'] = variant_name

    if not _topic_path_valid(level, subject, topic):
        message = 'Could not save that question.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 400
        flash_for('index', message, 'error')
        return redirect(url_for('index'))

    if not problem.get('question'):
        message = 'Could not save that question.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 400
        flash_for('index', message, 'error')
        return redirect(url_for('index'))

    try:
        with get_db() as conn:
            saved_id = save_problem(
                conn,
                current_user.id,
                level,
                subject,
                topic,
                mode,
                difficulty,
                problem,
            )
    except ValueError:
        message = 'You have reached the saved question limit (200). Delete some to save more.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 400
        flash_for('index', message, 'error')
        return redirect(url_for('index'))

    message = 'Question saved to your profile.'
    if wants_json:
        return jsonify({
            'ok': True,
            'message': message,
            'saved_id': saved_id,
            'saved_url': url_for('view_saved_problem', saved_id=saved_id),
        })

    flash_for('index', message, 'success')
    return redirect(url_for('index'))


@app.post('/saved-problems/<int:saved_id>/reroll')
@login_required
def reroll_saved_problem_route(saved_id):
    wants_json = _wants_json_response()

    if not _validate_csrf(request.form.get('csrf_token')):
        message = 'Your session expired. Please try again.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 403
        flash_for('view_saved_problem', message, 'error')
        return redirect(url_for('view_saved_problem', saved_id=saved_id))

    with get_db() as conn:
        saved = get_saved_problem(conn, current_user.id, saved_id)
    if not saved:
        message = 'Saved question not found.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 404
        flash_for('saved_problems_index', message, 'error')
        return redirect(url_for('saved_problems_index'))

    problem = saved['problem']
    variant_name = problem.get('variant_name')
    mode = normalize_mode(saved['mode'])
    level = saved['level']
    subject = saved['subject']
    topic = saved['topic']
    difficulty = saved['difficulty']

    try:
        topic_config = TOPICS[level][subject][topic]
    except KeyError:
        message = 'Could not refresh this question.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 400
        flash_for('view_saved_problem', message, 'error')
        return redirect(url_for('view_saved_problem', saved_id=saved_id))

    if not _can_reroll_variant(topic_config, mode, difficulty, variant_name):
        message = 'This saved question cannot be refreshed with new numbers.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 400
        flash_for('view_saved_problem', message, 'error')
        return redirect(url_for('view_saved_problem', saved_id=saved_id))

    try:
        new_problem = _reroll_variant_problem(topic_config, mode, difficulty, variant_name)
    except Exception:
        new_problem = None

    if not new_problem or not new_problem.get('question'):
        message = 'Could not refresh this question. Try again later.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 500
        flash_for('view_saved_problem', message, 'error')
        return redirect(url_for('view_saved_problem', saved_id=saved_id))

    new_problem = dict(new_problem)
    new_problem['variant_name'] = variant_name

    with get_db() as conn:
        updated = update_saved_problem(conn, current_user.id, saved_id, new_problem)
    if not updated:
        message = 'Saved question not found.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 404
        flash_for('saved_problems_index', message, 'error')
        return redirect(url_for('saved_problems_index'))

    message = 'New numbers generated for this saved question.'
    _sync_last_problem_payload(
        new_problem,
        level=level,
        subject=subject,
        topic=topic,
        mode=mode,
        difficulty=difficulty,
    )
    if wants_json:
        return jsonify({
            'ok': True,
            'message': message,
            'problem': _problem_client_payload(new_problem),
            'can_reroll_variant': True,
        })

    flash_for('view_saved_problem', message, 'success')
    return redirect(url_for('view_saved_problem', saved_id=saved_id))


@app.post('/saved-problems/<int:saved_id>/delete')
@login_required
def delete_saved_problem_route(saved_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('profile', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('profile'))

    with get_db() as conn:
        deleted = delete_saved_problem(conn, current_user.id, saved_id)
    if deleted:
        flash_for('profile', 'Saved question removed.', 'success')
    else:
        flash_for('profile', 'Saved question not found.', 'error')
    next_url = request.form.get('next') or url_for('profile')
    if not next_url.startswith('/'):
        next_url = url_for('profile')
    return redirect(next_url)


def _share_problem_from_data(user_id, data, visibility, note=''):
    share_id = None
    with get_db() as conn:
        share_id = create_shared_question(
            conn,
            user_id,
            data['level'],
            data['subject'],
            data['topic'],
            data['mode'],
            data['difficulty'],
            data['problem'],
            visibility=visibility,
            note=note,
        )
        record_activity_event(
            conn,
            user_id,
            ACTIVITY_QUESTION_SHARED,
            {
                'share_id': share_id,
                'level': data['level'],
                'subject': data['subject'],
                'topic': data['topic'],
                'topic_label': _topic_label(data['level'], data['subject'], data['topic']),
                'note': note,
            },
            visibility,
        )
    return share_id


@app.post('/shared-questions/share')
@login_required
def share_question_route():
    wants_json = _wants_json_response()
    err, remaining = _require_rate_limit('share', SHARE_DAILY_LIMIT, label='share')
    if err:
        if wants_json:
            body, status = err
            return body, status
        flash_for('index', 'Daily share limit reached. Try again tomorrow.', 'error')
        return redirect(request.referrer or url_for('index'))

    if not _validate_csrf(request.form.get('csrf_token')):
        message = 'Your session expired. Please try again.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 403
        flash_for('index', message, 'error')
        return redirect(request.referrer or url_for('index'))

    visibility = _normalize_share_visibility(
        request.form.get('visibility') or VISIBILITY_FOLLOWERS
    )
    note = (request.form.get('note') or '').strip()[:200]
    saved_id = request.form.get('saved_id', type=int)

    if saved_id:
        with get_db() as conn:
            saved = get_saved_problem(conn, current_user.id, saved_id)
        if not saved:
            message = 'Saved question not found.'
            if wants_json:
                return jsonify({'ok': False, 'error': message}), 404
            flash_for('profile', message, 'error')
            return redirect(url_for('profile'))
        data = {
            'level': saved['level'],
            'subject': saved['subject'],
            'topic': saved['topic'],
            'mode': normalize_mode(saved['mode']),
            'difficulty': saved['difficulty'],
            'problem': saved['problem'],
        }
    else:
        data = _problem_from_session_payload()
        if not data:
            message = 'Generate a question first, then share it.'
            if wants_json:
                return jsonify({'ok': False, 'error': message}), 400
            flash_for('index', message, 'error')
            return redirect(url_for('index'))

    try:
        share_id = _share_problem_from_data(current_user.id, data, visibility, note)
    except ValueError:
        message = 'You have reached the shared question limit (200).'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 400
        flash_for('index', message, 'error')
        return redirect(request.referrer or url_for('index'))

    share_url = url_for('view_shared_question', share_id=share_id)
    message = 'Question shared.'
    if wants_json:
        return jsonify({
            'ok': True,
            'message': message,
            'share_id': share_id,
            'share_url': share_url,
            'rate_limit_remaining': remaining,
        })
    flash_for('view_shared_question', message, 'success')
    return redirect(share_url)


@app.get('/shared/<int:share_id>')
def view_shared_question(share_id):
    with get_db() as conn:
        shared = get_shared_question(conn, share_id)
    if not shared:
        return 'Shared question not found', 404

    viewer_id = current_user.id if current_user.is_authenticated else None
    with get_db() as conn:
        if not can_view_share(conn, viewer_id, shared['user_id'], shared['visibility']):
            return render_template(
                'shared_question_private.html',
                owner_handle=shared.get('owner_handle'),
            )

    topic_label = _topic_label(shared['level'], shared['subject'], shared['topic'])
    _sync_last_problem_payload(
        shared['problem'],
        level=shared['level'],
        subject=shared['subject'],
        topic=shared['topic'],
        mode=normalize_mode(shared.get('mode', 'standard')),
        difficulty=shared['difficulty'],
    )
    return render_template(
        'shared_question.html',
        shared=shared,
        problem=shared['problem'],
        topic_label=topic_label,
        owner_handle=shared.get('owner_handle'),
    )


@app.route('/suggestions')
@login_required
def suggestions_inbox():
    status = request.args.get('status', SUGGESTION_PENDING)
    if status not in (SUGGESTION_PENDING, SUGGESTION_OPENED, SUGGESTION_DISMISSED, 'all'):
        status = SUGGESTION_PENDING
    with get_db() as conn:
        if status == 'all':
            items = list_suggestions_inbox(conn, current_user.id, limit=100)
        else:
            items = list_suggestions_inbox(conn, current_user.id, status=status, limit=100)
    for item in items:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])
    return render_template(
        'suggestions.html',
        suggestions=items,
        filter_status=status,
    )


@app.post('/suggestions')
@login_required
def create_suggestion_route():
    wants_json = _wants_json_response()
    err, remaining = _require_rate_limit('suggest', SUGGEST_DAILY_LIMIT, label='suggestion')
    if err:
        if wants_json:
            body, status = err
            return body, status
        flash_for('index', 'Daily suggestion limit reached. Try again tomorrow.', 'error')
        return redirect(request.referrer or url_for('index'))

    if not _validate_csrf(request.form.get('csrf_token')):
        message = 'Your session expired. Please try again.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 403
        flash_for('index', message, 'error')
        return redirect(request.referrer or url_for('index'))

    recipient_handle = normalize_handle(request.form.get('recipient_handle', ''))
    note = (request.form.get('note') or '').strip()[:200]
    saved_id = request.form.get('saved_id', type=int)

    if not recipient_handle:
        message = 'Enter a recipient handle.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 400
        flash_for('index', message, 'error')
        return redirect(request.referrer or url_for('index'))

    with get_db() as conn:
        recipient = get_user_by_handle(conn, recipient_handle)
    if not recipient or not recipient.is_active:
        message = 'User not found.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 404
        flash_for('index', message, 'error')
        return redirect(request.referrer or url_for('index'))

    if saved_id:
        with get_db() as conn:
            saved = get_saved_problem(conn, current_user.id, saved_id)
        if not saved:
            message = 'Saved question not found.'
            if wants_json:
                return jsonify({'ok': False, 'error': message}), 404
            flash_for('profile', message, 'error')
            return redirect(url_for('profile'))
        data = {
            'level': saved['level'],
            'subject': saved['subject'],
            'topic': saved['topic'],
            'mode': normalize_mode(saved['mode']),
            'difficulty': saved['difficulty'],
            'problem': saved['problem'],
        }
    else:
        data = _problem_from_session_payload()
        if not data:
            message = 'Generate a question first, then suggest it.'
            if wants_json:
                return jsonify({'ok': False, 'error': message}), 400
            flash_for('index', message, 'error')
            return redirect(url_for('index'))

    try:
        with get_db() as conn:
            suggestion_id = create_suggestion(
                conn,
                current_user.id,
                recipient.id,
                data['level'],
                data['subject'],
                data['topic'],
                data['mode'],
                data['difficulty'],
                data['problem'],
                note=note,
            )
            record_activity_event(
                conn,
                current_user.id,
                ACTIVITY_SUGGESTION_SENT,
                {
                    'suggestion_id': suggestion_id,
                    'recipient_handle': recipient.handle,
                    'level': data['level'],
                    'subject': data['subject'],
                    'topic': data['topic'],
                    'topic_label': _topic_label(data['level'], data['subject'], data['topic']),
                },
                VISIBILITY_FOLLOWERS,
            )
            topic_label = _topic_label(data['level'], data['subject'], data['topic'])
            _notify_suggestion_received(
                conn,
                recipient.id,
                current_user.handle,
                suggestion_id,
                topic_label,
            )
    except ValueError as exc:
        if str(exc) == 'self_suggest':
            message = 'You cannot suggest a question to yourself.'
        else:
            message = 'That user has too many pending suggestions.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 400
        flash_for('index', message, 'error')
        return redirect(request.referrer or url_for('index'))

    message = f'Question sent to @{recipient.handle}.'
    if wants_json:
        return jsonify({'ok': True, 'message': message, 'suggestion_id': suggestion_id})
    flash_for('suggestions_inbox', message, 'success')
    return redirect(url_for('suggestions_inbox'))


@app.get('/suggestions/<int:suggestion_id>')
@login_required
def view_suggestion(suggestion_id):
    with get_db() as conn:
        item = get_suggestion(conn, suggestion_id, recipient_id=current_user.id)
        if item:
            mark_suggestion_opened(conn, suggestion_id, current_user.id)
            mark_suggestion_notifications_read(conn, current_user.id, suggestion_id)
    if not item:
        return 'Suggestion not found', 404
    topic_label = _topic_label(item['level'], item['subject'], item['topic'])
    _sync_last_problem_payload(
        item['problem'],
        level=item['level'],
        subject=item['subject'],
        topic=item['topic'],
        mode=normalize_mode(item.get('mode', 'standard')),
        difficulty=item['difficulty'],
    )
    return render_template(
        'suggestion_view.html',
        suggestion=item,
        problem=item['problem'],
        topic_label=topic_label,
    )


@app.post('/suggestions/<int:suggestion_id>/dismiss')
@login_required
def dismiss_suggestion_route(suggestion_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('suggestions_inbox', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('suggestions_inbox'))
    with get_db() as conn:
        dismissed = dismiss_suggestion(conn, suggestion_id, current_user.id)
    if dismissed:
        flash_for('suggestions_inbox', 'Suggestion dismissed.', 'success')
    else:
        flash_for('suggestions_inbox', 'Suggestion not found.', 'error')
    return redirect(url_for('suggestions_inbox'))


@app.post('/quiz-attempts/<int:attempt_id>/share')
@login_required
def share_quiz_attempt_route(attempt_id):
    wants_json = _wants_json_response()
    if not _validate_csrf(request.form.get('csrf_token')):
        message = 'Your session expired. Please try again.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 403
        flash_for('profile', message, 'error')
        return redirect(url_for('profile'))

    visibility = _normalize_share_visibility(
        request.form.get('visibility') or VISIBILITY_FOLLOWERS
    )
    with get_db() as conn:
        attempt = get_quiz_attempt(conn, current_user.id, attempt_id)
    if not attempt:
        message = 'Quiz attempt not found.'
        if wants_json:
            return jsonify({'ok': False, 'error': message}), 404
        flash_for('profile', message, 'error')
        return redirect(url_for('profile'))

    _record_user_activity(
        current_user.id,
        ACTIVITY_QUIZ_COMPLETED,
        {
            'level': attempt['level'],
            'subject': attempt['subject'],
            'topic': attempt['topic'],
            'topic_label': _topic_label(attempt['level'], attempt['subject'], attempt['topic']),
            'score': attempt['score'],
            'total': attempt['total'],
            'attempt_id': attempt_id,
            'shared': True,
        },
        visibility,
    )
    message = 'Quiz score shared to your activity feed.'
    if wants_json:
        return jsonify({'ok': True, 'message': message})
    flash_for('view_quiz_attempt', message, 'success')
    return redirect(url_for('view_quiz_attempt', attempt_id=attempt_id))


@app.post('/api/v1/shared-questions')
@login_required
def api_v1_create_share():
    err, remaining = _require_rate_limit('share', SHARE_DAILY_LIMIT, label='share')
    if err:
        return err

    payload = request.get_json(silent=True) or {}
    visibility = _normalize_share_visibility(
        payload.get('visibility') or VISIBILITY_FOLLOWERS
    )
    note = (payload.get('note') or '').strip()[:200]
    saved_id = payload.get('saved_id')

    if saved_id:
        with get_db() as conn:
            saved = get_saved_problem(conn, current_user.id, int(saved_id))
        if not saved:
            return _api_error('Saved question not found', 404, 'not_found')
        data = {
            'level': saved['level'],
            'subject': saved['subject'],
            'topic': saved['topic'],
            'mode': normalize_mode(saved['mode']),
            'difficulty': saved['difficulty'],
            'problem': saved['problem'],
        }
    else:
        data = _problem_from_session_payload()
        if not data:
            return _api_error('Generate a question first', 400, 'no_problem')

    try:
        share_id = _share_problem_from_data(current_user.id, data, visibility, note)
    except ValueError:
        return _api_error('Shared question limit reached', 400, 'share_limit')

    return jsonify({
        'ok': True,
        'share_id': share_id,
        'share_url': url_for('view_shared_question', share_id=share_id),
        'rate_limit_remaining': remaining,
    })


@app.get('/api/v1/shared-questions/<int:share_id>')
def api_v1_get_share(share_id):
    with get_db() as conn:
        shared = get_shared_question(conn, share_id)
    if not shared:
        return _api_error('Shared question not found', 404, 'not_found')

    viewer_id = current_user.id if current_user.is_authenticated else None
    with get_db() as conn:
        if not can_view_share(conn, viewer_id, shared['user_id'], shared['visibility']):
            return _api_error('Shared question is not accessible', 403, 'not_accessible')

    return jsonify({
        'ok': True,
        'share': {
            'id': shared['id'],
            'owner_handle': shared.get('owner_handle'),
            'level': shared['level'],
            'subject': shared['subject'],
            'topic': shared['topic'],
            'topic_label': _topic_label(shared['level'], shared['subject'], shared['topic']),
            'mode': shared['mode'],
            'difficulty': shared['difficulty'],
            'note': shared.get('note') or '',
            'created_at': shared['created_at'],
            'problem': _problem_client_payload(shared['problem']),
        },
    })


@app.get('/api/v1/me/suggestions')
@login_required
def api_v1_list_suggestions():
    status = request.args.get('status', SUGGESTION_PENDING)
    with get_db() as conn:
        if status == 'all':
            items = list_suggestions_inbox(conn, current_user.id, limit=50)
        elif status in (SUGGESTION_PENDING, SUGGESTION_OPENED, SUGGESTION_DISMISSED):
            items = list_suggestions_inbox(conn, current_user.id, status=status, limit=50)
        else:
            return _api_error('Invalid status', 400, 'invalid_status')
    out = []
    for item in items:
        out.append({
            'id': item['id'],
            'sender_handle': item['sender_handle'],
            'status': item['status'],
            'note': item.get('note') or '',
            'topic_label': _topic_label(item['level'], item['subject'], item['topic']),
            'created_at': item['created_at'],
            'url': url_for('view_suggestion', suggestion_id=item['id']),
        })
    return jsonify({'ok': True, 'suggestions': out})


@app.post('/api/v1/suggestions')
@login_required
def api_v1_create_suggestion():
    err, remaining = _require_rate_limit('suggest', SUGGEST_DAILY_LIMIT, label='suggestion')
    if err:
        return err

    payload = request.get_json(silent=True) or {}
    recipient_handle = normalize_handle(payload.get('recipient_handle', ''))
    note = (payload.get('note') or '').strip()[:200]
    saved_id = payload.get('saved_id')

    if not recipient_handle:
        return _api_error('recipient_handle is required', 400, 'invalid_field')

    with get_db() as conn:
        recipient = get_user_by_handle(conn, recipient_handle)
    if not recipient or not recipient.is_active:
        return _api_error('User not found', 404, 'user_not_found')

    if saved_id:
        with get_db() as conn:
            saved = get_saved_problem(conn, current_user.id, int(saved_id))
        if not saved:
            return _api_error('Saved question not found', 404, 'not_found')
        data = {
            'level': saved['level'],
            'subject': saved['subject'],
            'topic': saved['topic'],
            'mode': normalize_mode(saved['mode']),
            'difficulty': saved['difficulty'],
            'problem': saved['problem'],
        }
    else:
        data = _problem_from_session_payload()
        if not data:
            return _api_error('Generate a question first', 400, 'no_problem')

    try:
        with get_db() as conn:
            suggestion_id = create_suggestion(
                conn,
                current_user.id,
                recipient.id,
                data['level'],
                data['subject'],
                data['topic'],
                data['mode'],
                data['difficulty'],
                data['problem'],
                note=note,
            )
            record_activity_event(
                conn,
                current_user.id,
                ACTIVITY_SUGGESTION_SENT,
                {
                    'suggestion_id': suggestion_id,
                    'recipient_handle': recipient.handle,
                    'level': data['level'],
                    'subject': data['subject'],
                    'topic': data['topic'],
                    'topic_label': _topic_label(data['level'], data['subject'], data['topic']),
                },
                VISIBILITY_FOLLOWERS,
            )
            topic_label = _topic_label(data['level'], data['subject'], data['topic'])
            _notify_suggestion_received(
                conn,
                recipient.id,
                current_user.handle,
                suggestion_id,
                topic_label,
            )
    except ValueError as exc:
        code = 'self_suggest' if str(exc) == 'self_suggest' else 'inbox_limit'
        message = (
            'You cannot suggest a question to yourself'
            if code == 'self_suggest'
            else 'That user has too many pending suggestions'
        )
        return _api_error(message, 400, code)

    return jsonify({
        'ok': True,
        'suggestion_id': suggestion_id,
        'url': url_for('view_suggestion', suggestion_id=suggestion_id),
        'rate_limit_remaining': remaining,
    })


@app.post('/api/v1/suggestions/<int:suggestion_id>/dismiss')
@login_required
def api_v1_dismiss_suggestion(suggestion_id):
    with get_db() as conn:
        dismissed = dismiss_suggestion(conn, suggestion_id, current_user.id)
    if not dismissed:
        return _api_error('Suggestion not found', 404, 'not_found')
    return jsonify({'ok': True})


@app.get('/api/lesson-progress/<level>/<subject>/<topic>')
@login_required
def api_get_lesson_progress(level, subject, topic):
    topic = _resolve_topic_slug(level, subject, topic)
    if not _topic_path_valid(level, subject, topic):
        return _legacy_api_response(
            {'ok': False, 'error': 'Topic not found', 'code': 'topic_not_found'},
            404,
        )
    with get_db() as conn:
        progress = get_lesson_progress(conn, current_user.id, level, subject, topic)
    return _legacy_api_response({'ok': True, 'progress': progress})


@app.post('/api/lesson-progress')
@login_required
def api_save_lesson_progress():
    payload = request.get_json(silent=True) or {}
    if not _validate_csrf(payload.get('csrf_token')):
        return _legacy_api_response(
            {'ok': False, 'error': 'Invalid session', 'code': 'invalid_csrf'},
            403,
        )

    level = payload.get('level', '')
    subject = payload.get('subject', '')
    topic = _resolve_topic_slug(level, subject, payload.get('topic', ''))
    section_key = (payload.get('section_key') or '').strip()
    section_label = (payload.get('section_label') or '').strip()[:200]
    completed_keys = payload.get('completed_keys')
    if completed_keys is not None:
        if not isinstance(completed_keys, list):
            return _legacy_api_response(
                {'ok': False, 'error': 'Invalid completed steps', 'code': 'invalid_field'},
                400,
            )
        completed_keys = [
            str(key).strip()[:80]
            for key in completed_keys
            if str(key).strip()
        ]
    step_total = _coerce_step_total(payload.get('step_total'))

    if not _topic_path_valid(level, subject, topic):
        return _legacy_api_response(
            {'ok': False, 'error': 'Topic not found', 'code': 'topic_not_found'},
            404,
        )
    if not section_key or len(section_key) > 80:
        return _legacy_api_response(
            {'ok': False, 'error': 'Invalid section', 'code': 'invalid_field'},
            400,
        )

    progress = _apply_lesson_progress_update(
        current_user.id,
        level,
        subject,
        topic,
        section_key,
        section_label,
        completed_keys=completed_keys,
        step_total=step_total,
    )
    return _legacy_api_response({'ok': True, 'progress': progress})


@app.post('/lesson-progress/<level>/<subject>/<topic>/clear')
@login_required
def clear_lesson_progress_route(level, subject, topic):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('profile', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('profile'))

    with get_db() as conn:
        clear_lesson_progress(conn, current_user.id, level, subject, topic)
    flash_for('profile', 'Lesson bookmark cleared.', 'success')
    return redirect(url_for('profile'))


@app.route('/quiz-attempts/<int:attempt_id>')
@login_required
def view_quiz_attempt(attempt_id):
    with get_db() as conn:
        attempt = get_quiz_attempt(conn, current_user.id, attempt_id)
    if not attempt:
        return 'Quiz attempt not found', 404
    if not attempt.get('problems'):
        flash_for('profile', 
            'Full review is not available for this older attempt. Try a new quiz on the same topic.',
            'error',
        )
        return redirect(url_for('profile'))

    topic_name = _topic_label(attempt['level'], attempt['subject'], attempt['topic'])
    g.lesson_meta = _lesson_meta_for_topic(
        attempt['level'],
        attempt['subject'],
        attempt['topic'],
        quiz_review=True,
    )
    lesson_url = url_for(
        'topic_page',
        level=attempt['level'],
        subject=attempt['subject'],
        topic=attempt['topic'],
    )
    problems = enrich_quiz_attempt_problems(attempt['problems'], attempt['answers'])
    # E10 phase 5, honest XP: the effort points the quiz recorded, shown once, on the page the pupil lands on after submitting
    held = session.get('pb_qxp') if _pending_owned() else None
    quiz_xp = 0
    earned = None
    if isinstance(held, list) and len(held) == 2 and held[0] == attempt_id:
        quiz_xp = int(held[1] or 0)
        session.pop('pb_qxp', None)
        # E11 Phase 4 (plan 4.2): what this quiz earned, under the score ring, on the page a pupil lands on after submitting
        earned = _results_earned(attempt['level'], attempt['subject'], attempt['topic'], quiz_xp)
    return _render_quiz_results(
        problems,
        attempt['score'],
        attempt['total'],
        topic_name,
        lesson_url,
        attempt['level'],
        attempt['subject'],
        attempt['topic'],
        attempt_date=attempt['created_at'][:10] if attempt.get('created_at') else None,
        back_url=url_for('profile'),
        back_label='← Back to profile',
        show_wrong_explanations_only=True,
        quiz_attempt_id=attempt_id,
        quiz_xp=quiz_xp,
        earned=earned,
    )


def _results_earned(level, subject, topic, quiz_xp):
    """The results strip: the level bar from before this quiz's points to after them, and the topic's mastery path with its
    next step. Also the day's Close to a badge card, when one is near."""
    with get_db() as conn:
        after = lifetime_effort_xp(conn, current_user.id)
        out = {'bar': progress_bits.level_bar(after - int(quiz_xp or 0), after, xp_level_progress), 'labels': progress_bits.LABELS}
        if _lesson_quiz_available(level, subject, topic):
            out['path'] = progress_bits.path(conn, current_user.id, level, subject, topic)
        _note_near_badge(conn, current_user.id)
    return out


def _lesson_assist_client_ip():
    forwarded = request.headers.get('X-Forwarded-For', '')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.remote_addr or 'unknown'


def _lesson_assist_session_key():
    sid = session.get('lesson_assist_sid')
    if not sid:
        sid = str(uuid.uuid4())
        session['lesson_assist_sid'] = sid
        session.modified = True
    return sid


def _lesson_assist_usage_count(day, client_key):
    with get_db() as conn:
        row = conn.execute(
            "SELECT count FROM lesson_assist_usage WHERE day = ? AND client_key = ?",
            (day, client_key),
        ).fetchone()
    return int(row['count']) if row else 0


def _lesson_assist_increment(day, client_key):
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO lesson_assist_usage (day, client_key, count)
            VALUES (?, ?, 1)
            ON CONFLICT(day, client_key) DO UPDATE SET count = count + 1
            """,
            (day, client_key),
        )
        conn.commit()


def _lesson_assist_rate_limit():
    """Return (allowed, remaining, error_code)."""
    if not lesson_assist_enabled():
        return False, 0, 'assistant_unavailable'

    day = date.today().isoformat()
    ip_key = f"ip:{_client_ip_hash()}"
    session_key = f"session:{_lesson_assist_session_key()}"

    ip_count = _lesson_assist_usage_count(day, ip_key)
    session_count = _lesson_assist_usage_count(day, session_key)
    ip_max = daily_limit_ip()
    session_max = daily_limit_session()

    if ip_count >= ip_max or session_count >= session_max:
        return False, 0, 'rate_limited'

    remaining = min(ip_max - ip_count, session_max - session_count)
    return True, remaining, None


def _lesson_assist_record_usage():
    day = date.today().isoformat()
    _lesson_assist_increment(day, f"ip:{_client_ip_hash()}")
    _lesson_assist_increment(day, f"session:{_lesson_assist_session_key()}")


def _lesson_assist_error(status, code, message, retry_after_sec=None):
    payload = {
        'ok': False,
        'error': {
            'code': code,
            'message': message,
        },
    }
    if retry_after_sec is not None:
        payload['error']['retryAfterSec'] = retry_after_sec
    return jsonify(payload), status


@app.route('/api/lesson/explain', methods=['POST'])
def lesson_explain():
    if not lesson_assist_enabled():
        return _lesson_assist_error(
            503,
            'assistant_unavailable',
            'The lesson assistant is not configured on this server.',
        )

    allowed, remaining, limit_code = _lesson_assist_rate_limit()
    if not allowed:
        if limit_code == 'rate_limited':
            return _lesson_assist_error(
                429,
                'rate_limited',
                "You've used today's explanation limit. Try again tomorrow.",
                retry_after_sec=86400,
            )
        return _lesson_assist_error(
            503,
            'assistant_unavailable',
            'The lesson assistant is not available right now.',
        )

    payload = request.get_json(silent=True)
    normalized, validation_error = validate_payload(payload)
    if validation_error:
        return _lesson_assist_error(
            400,
            validation_error['code'],
            validation_error['message'],
        )

    ctx = normalized['context']
    try:
        TOPICS[ctx['level']][ctx['subject']][ctx['topic']]
    except KeyError:
        return _lesson_assist_error(400, 'invalid_context', 'Unknown lesson topic.')

    try:
        result = generate_explanation(normalized)
    except RuntimeError as exc:
        app.logger.warning('Lesson assist provider error: %s', exc)
        return _lesson_assist_error(
            503,
            'assistant_unavailable',
            user_facing_error(exc),
        )
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        app.logger.warning('Lesson assist error: %s', exc)
        return _lesson_assist_error(
            503,
            'assistant_unavailable',
            user_facing_error(exc),
        )

    _lesson_assist_record_usage()
    _, remaining_after, _ = _lesson_assist_rate_limit()

    meta = result.get('meta') or {}
    meta['remainingToday'] = remaining_after

    return jsonify({
        'ok': True,
        'explanation': result['explanation'],
        'meta': meta,
    })


@app.route('/quicktest/start', methods=['POST'])
def quicktest_start():
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('index', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('index'))
    level = request.form.get('level', 'gcse')
    subject = request.form.get('subject', 'physics')
    topic = _resolve_topic_slug(level, subject, request.form.get('topic', 'forces'))
    difficulty = request.form.get('difficulty', 'foundational')
    if difficulty not in DIFFICULTIES:
        flash_for('index', 'Choose a difficulty from the list.', 'error')
        return redirect(url_for('index'))
    mode = _normalize_generator_mode(
        level,
        subject,
        topic,
        request.form.get('mode', 'standard'),
        difficulty=difficulty,
    )
    if not can_access_difficulty(current_user, difficulty):
        flash_for('index', 'Difficult questions require a free account. Sign up or log in to continue.', 'error')
        return redirect(url_for('index'))
    allowed, _remaining = _api_rate_limit('quicktest', QUICKTEST_DAILY_LIMIT)
    if not allowed:
        flash_for('index', 'Daily quick test limit reached. Please try again tomorrow.', 'error')
        return redirect(url_for('index'))

    try:
        problems, topic_config = build_quicktest_problems(
            level, subject, topic, mode, difficulty, TOPICS
        )
    except KeyError:
        return 'Invalid topic', 400

    data = {
        'problems': problems,
        'answers': [],
        'index': 0,
        'topic_name': topic_config.get('name', topic),
        'level': level,
        'subject': subject,
        'topic': topic,
        'difficulty': difficulty,
        'mode': mode,
        'owner_user_id': current_user.id if current_user.is_authenticated else None,
    }
    _save_qt(data)
    return redirect(url_for('quicktest_question'))

@app.route('/quicktest', methods=['GET'])
def quicktest_question():
    data = _load_qt()
    if not data:
        return redirect(url_for('index'))
    idx = data['index']
    if idx >= len(data['problems']):
        return redirect(url_for('quicktest_results'))
    problem = data['problems'][idx]
    _sync_last_problem_payload(
        problem,
        level=data.get('level', 'gcse'),
        subject=data.get('subject', 'physics'),
        topic=data.get('topic', 'forces'),
        mode=data.get('mode', 'standard'),
        difficulty=data.get('difficulty', 'foundational'),
        source='quicktest',
    )
    return render_template(
        'quicktest_question.html',
        problem=problem,
        current=idx + 1,
        total=len(data['problems']),
        topic_name=data['topic_name'],
        qt_level=data.get('level', 'gcse'),
        qt_subject=data.get('subject', 'physics'),
        qt_topic=data.get('topic', 'forces'),
        qt_mode=data.get('mode', 'standard'),
        qt_difficulty=data.get('difficulty', 'foundational'),
        retry_mode=data.get('retry_mode', False),
    )

@app.route('/quicktest/next', methods=['POST'])
def quicktest_next():
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('index', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('index'))
    data = _load_qt()
    if not data:
        return redirect(url_for('index'))

    problems = data.get('problems') or []
    idx = int(data.get('index', 0))
    if idx < len(problems):
        answers = list(data.get('answers') or [])
        answers.append(_quicktest_answer_from_form(problems[idx], request.form))
        data['answers'] = answers

    data['index'] = idx + 1
    _save_qt(data)
    if data['index'] >= len(problems):
        return redirect(url_for('quicktest_results'))
    return redirect(url_for('quicktest_question'))

@app.route('/lesson-quiz/<level>/<subject>/<topic>')
def lesson_mcq_quiz(level, subject, topic):
    if not _lesson_quiz_available(level, subject, topic):
        return 'Lesson quiz not available for this topic', 404

    try:
        topic_config = TOPICS[level][subject][topic]
    except KeyError:
        return 'Topic not found', 404

    data = None
    if session.pop('lq_resume', None):
        existing = _load_lq()
        if (
            existing
            and existing.get('topic') == topic
            and existing.get('level') == level
            and existing.get('subject') == subject
            and existing.get('problems')
        ):
            data = existing
            data.setdefault('index', 0)
            data.setdefault('answers', [])

    if data is None:
        try:
            problems = build_lesson_quiz(level, subject, topic, topic_config)
        except ValueError:
            return 'Lesson quiz not available for this topic', 404
        data = {
            'problems': problems,
            'answers': [],
            'index': 0,
            'topic_name': topic_config.get('name', topic),
            'level': level,
            'subject': subject,
            'topic': topic,
            'lesson_url': url_for('topic_page', level=level, subject=subject, topic=topic),
            'total': len(problems),
            'retry_mode': False,
        }
        _save_lq(data)

    problems = data['problems']
    if lesson_quiz_problems_are_mixed(problems):
        return redirect(url_for('lesson_mcq_question', level=level, subject=subject, topic=topic))

    return render_template(
        'lesson_mcq_quiz.html',
        problems=problems,
        topic_name=data['topic_name'],
        lesson_url=data['lesson_url'],
        level=level,
        subject=subject,
        topic=topic,
        total=len(problems),
        retry_mode=data.get('retry_mode', False),
    )


def _render_lesson_quiz_question(data, level, subject, topic):
    problems = data.get('problems') or []
    idx = int(data.get('index', 0))
    if idx >= len(problems):
        return redirect(url_for('lesson_mcq_results', level=level, subject=subject, topic=topic))
    problem = problems[idx]
    _sync_last_problem_payload(
        problem,
        level=level,
        subject=subject,
        topic=topic,
        mode='lesson',
        difficulty=problem.get('difficulty', 'foundational'),
    )
    return render_template(
        'lesson_quiz_question.html',
        problem=problem,
        current=idx + 1,
        total=len(problems),
        topic_name=data['topic_name'],
        lesson_url=data['lesson_url'],
        level=level,
        subject=subject,
        topic=topic,
        qt_level=level,
        qt_subject=subject,
        qt_topic=topic,
        qt_mode='lesson',
        qt_difficulty=problem.get('difficulty', 'foundational'),
        retry_mode=data.get('retry_mode', False),
    )


@app.route('/lesson-quiz/<level>/<subject>/<topic>/question')
def lesson_mcq_question(level, subject, topic):
    if not _lesson_quiz_available(level, subject, topic):
        return 'Lesson quiz not available for this topic', 404
    data = _load_lq()
    if (
        not data
        or data.get('topic') != topic
        or data.get('level') != level
        or data.get('subject') != subject
    ):
        return redirect(url_for('lesson_mcq_quiz', level=level, subject=subject, topic=topic))
    return _render_lesson_quiz_question(data, level, subject, topic)


@app.route('/lesson-quiz/<level>/<subject>/<topic>/next', methods=['POST'])
def lesson_mcq_next(level, subject, topic):
    if not _lesson_quiz_available(level, subject, topic):
        return 'Lesson quiz not available for this topic', 404
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('lesson_mcq_quiz', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('lesson_mcq_quiz', level=level, subject=subject, topic=topic))

    data = _load_lq()
    if (
        not data
        or data.get('topic') != topic
        or data.get('level') != level
        or data.get('subject') != subject
    ):
        return redirect(url_for('lesson_mcq_quiz', level=level, subject=subject, topic=topic))

    problems = data.get('problems') or []
    idx = int(data.get('index', 0))
    if idx < len(problems):
        captured = _quicktest_answer_from_form(problems[idx], request.form)
        graded = grade_lesson_quiz_problem(problems[idx], captured.get('user_answer'))
        answers = list(data.get('answers') or [])
        answers.append(graded['user_answer'])
        data['answers'] = answers
        data['index'] = idx + 1
        _save_lq(data)

    if data['index'] >= len(problems):
        score = _lesson_quiz_score(problems, data.get('answers') or [])
        data['score'] = score
        _save_lq(data)
        if current_user.is_authenticated:
            with get_db() as conn:
                attempt_id = record_quiz_attempt(
                    conn,
                    current_user.id,
                    level,
                    subject,
                    topic,
                    score,
                    data.get('total', len(problems)),
                    data.get('answers') or [],
                    problems,
                    is_retry=bool(data.get('retry_mode')),
                )
            _track_quiz_completed(
                level,
                subject,
                topic,
                score,
                data.get('total', len(problems)),
            )
            # E10 review fix 4: the one-question-at-a-time path finishes like /submit does (perfect stage, toast, personal best, XP line)
            quiz_total = data.get('total', len(problems))
            _note_quiz_finished(
                current_user.id, level, subject, topic, score, quiz_total, attempt_id,
                wrong=quiz_total - score, retry_mode=bool(data.get('retry_mode')),
            )
            _claim_pending()
            session['pb_qxp'] = [int(attempt_id), effort_weight(ACTIVITY_QUIZ_COMPLETED)]
            return redirect(url_for('view_quiz_attempt', attempt_id=attempt_id))
        return redirect(url_for('lesson_mcq_results', level=level, subject=subject, topic=topic))
    return redirect(url_for('lesson_mcq_question', level=level, subject=subject, topic=topic))


@app.route('/lesson-quiz/<level>/<subject>/<topic>/submit', methods=['POST'])
def lesson_mcq_submit(level, subject, topic):
    if not _lesson_quiz_available(level, subject, topic):
        return 'Lesson quiz not available for this topic', 404

    data = _load_lq()
    if not data or data.get('topic') != topic:
        return redirect(url_for('lesson_mcq_quiz', level=level, subject=subject, topic=topic))

    answers = []
    for i, problem in enumerate(data['problems']):
        raw = (request.form.get(f'answer_{i}', '') or '').strip()
        graded = grade_lesson_quiz_problem(problem, raw)
        answers.append(graded['user_answer'])
    score = _lesson_quiz_score(data['problems'], answers)

    data['answers'] = answers
    data['score'] = score
    _save_lq(data)

    if current_user.is_authenticated:
        with get_db() as conn:
            attempt_id = record_quiz_attempt(
                conn,
                current_user.id,
                level,
                subject,
                topic,
                score,
                data.get('total', len(data['problems'])),
                answers,
                data['problems'],
                is_retry=bool(data.get('retry_mode')),
            )
        _track_quiz_completed(
            level,
            subject,
            topic,
            score,
            data.get('total', len(data['problems'])),
        )
        quiz_total = data.get('total', len(data['problems']))
        _note_quiz_finished(
            current_user.id, level, subject, topic, score, quiz_total, attempt_id,
            wrong=quiz_total - score, retry_mode=bool(data.get('retry_mode')),
        )
        _claim_pending()
        session['pb_qxp'] = [int(attempt_id), effort_weight(ACTIVITY_QUIZ_COMPLETED)]   # the XP line on the results page, once
        return redirect(url_for('view_quiz_attempt', attempt_id=attempt_id))

    return redirect(url_for('lesson_mcq_results', level=level, subject=subject, topic=topic))


@app.route('/lesson-quiz/<level>/<subject>/<topic>/retry-wrong', methods=['POST'])
def lesson_mcq_retry_wrong(level, subject, topic):
    if not _lesson_quiz_available(level, subject, topic):
        return 'Lesson quiz not available for this topic', 404
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('lesson_mcq_results', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('lesson_mcq_results', level=level, subject=subject, topic=topic))

    data = _load_lq()
    if not data or data.get('topic') != topic or 'answers' not in data:
        return redirect(url_for('lesson_mcq_quiz', level=level, subject=subject, topic=topic))

    wrong_problems = []
    for i, problem in enumerate(data['problems']):
        user_answer = _lesson_quiz_user_answer(data.get('answers') or [], i)
        if not grade_lesson_quiz_problem(problem, user_answer)['correct']:
            wrong_problems.append(problem)
    if not wrong_problems:
        return redirect(url_for('lesson_mcq_results', level=level, subject=subject, topic=topic))

    retry_data = {
        'problems': wrong_problems,
        'answers': [],
        'index': 0,
        'topic_name': data['topic_name'],
        'level': level,
        'subject': subject,
        'topic': topic,
        'lesson_url': data['lesson_url'],
        'total': len(wrong_problems),
        'retry_mode': True,
    }
    _save_lq(retry_data)
    session['lq_resume'] = True
    session.modified = True
    return redirect(url_for('lesson_mcq_quiz', level=level, subject=subject, topic=topic))


@app.route('/lesson-quiz/<level>/<subject>/<topic>/results')
def lesson_mcq_results(level, subject, topic):
    if not _lesson_quiz_available(level, subject, topic):
        return 'Lesson quiz not available for this topic', 404

    data = _load_lq()
    if not data or data.get('topic') != topic or 'answers' not in data:
        return redirect(url_for('lesson_mcq_quiz', level=level, subject=subject, topic=topic))

    enriched = []
    answers = data.get('answers') or []
    for i, problem in enumerate(data['problems']):
        p = dict(problem)
        user_answer = _lesson_quiz_user_answer(answers, i)
        graded = grade_lesson_quiz_problem(problem, user_answer)
        p['user_answer'] = user_answer
        p['answered_correctly'] = graded['correct']
        p['score'] = graded['score']
        p['score_total'] = graded['score_total']
        if not graded['correct']:
            message = graded_message(problem, user_answer, level=level, subject=subject, topic=topic)
            if message:
                p['hint_message'] = message
        enriched.append(p)

    score = data.get('score')
    if score is None:
        score = _lesson_quiz_score(data['problems'], answers)

    return _render_quiz_results(
        enriched,
        score,
        data.get('total', len(enriched)),
        data['topic_name'],
        data['lesson_url'],
        level,
        subject,
        topic,
        show_wrong_explanations_only=False,
        can_retry_wrong=True,
    )


@app.route('/quicktest/results', methods=['GET'])
def quicktest_results():
    data = _load_qt()
    if not data:
        return redirect(url_for('index'))
    problems = data['problems']
    answers = data.get('answers') or []
    total_marks = sum(p['marks'] for p in problems)
    summary = _quicktest_results_summary(problems, answers)
    wrong_count = _quicktest_wrong_count(problems, answers)
    attempt_id = _finalize_quicktest_session(data)
    if attempt_id and current_user.is_authenticated:
        with get_db() as conn:
            _note_near_badge(conn, current_user.id)   # E11 Phase 4: Close to a badge, at most once a day
    # the note on a wrong multiple-choice pick shows here, after the test (docs/GCSE_MATHS_HINTS.md Phase 4)
    pick_notes = [
        option_notes.picked_note(p, (answers[i] or {}).get('user_answer')) if i < len(answers) and not (answers[i] or {}).get('correct') else ''
        for i, p in enumerate(problems)
    ]
    return render_template(
        'quicktest_results.html',
        problems=problems,
        answers=answers,
        pick_notes=pick_notes,
        topic_name=data['topic_name'],
        total_marks=total_marks,
        quiz_attempt_id=attempt_id,
        wrong_count=wrong_count,
        can_retry_wrong=wrong_count > 0,
        **summary,
    )


@app.route('/quicktest/retry-wrong', methods=['POST'])
def quicktest_retry_wrong():
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('quicktest_results', 'Your session expired. Please try again.', 'error')
        return redirect(url_for('quicktest_results'))
    data = _load_qt()
    if not data or not data.get('answers'):
        return redirect(url_for('index'))

    wrong_problems = []
    for problem, answer in zip(data['problems'], data['answers']):
        if _quicktest_answer_is_wrong(problem, answer):
            wrong_problems.append(problem)
    if not wrong_problems:
        return redirect(url_for('quicktest_results'))

    retry_data = {
        'problems': wrong_problems,
        'answers': [],
        'index': 0,
        'topic_name': data['topic_name'],
        'level': data.get('level', 'gcse'),
        'subject': data.get('subject', 'physics'),
        'topic': data.get('topic', 'forces'),
        'difficulty': data.get('difficulty', 'foundational'),
        'mode': data.get('mode', 'standard'),
        'owner_user_id': data.get('owner_user_id'),
        'retry_mode': True,
    }
    _save_qt(retry_data)
    return redirect(url_for('quicktest_question'))


# --- Phase E: challenges, study pairs, question of the day ---


@app.route('/challenges')
@login_required
def challenges_list():
    with get_db() as conn:
        challenges = list_challenges_for_user(conn, current_user.id, limit=50)
    for item in challenges:
        item['topic_label'] = _topic_label(item['level'], item['subject'], item['topic'])
        item['summary'] = serialize_challenge(item, current_user.id)
    return render_template('challenges.html', challenges=challenges)


@app.route('/challenges/new', methods=['GET', 'POST'])
@login_required
def challenge_new():
    opponent_handle = (request.args.get('handle') or request.form.get('handle') or '').strip().lstrip('@')
    topic_choices = _mcq_topic_choices()
    errors = {}

    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            errors['form'] = 'Your session expired. Please try again.'
        else:
            err, _ = _require_rate_limit('challenge_create', CHALLENGE_DAILY_LIMIT, label='challenge')
            if err:
                flash_for('challenge_new', err.get_json()['error'], 'error')
                return redirect(url_for('challenge_new', handle=opponent_handle))
            opponent_handle = (request.form.get('handle') or '').strip().lstrip('@')
            parsed = _parse_topic_choice(request.form.get('topic_choice'))
            if not opponent_handle:
                errors['handle'] = 'Choose a friend to challenge.'
            if not parsed:
                errors['topic'] = 'Choose a topic.'
            if not errors:
                with get_db() as conn:
                    opponent = get_user_by_handle(conn, opponent_handle)
                    if not opponent or not opponent.is_active:
                        errors['handle'] = 'User not found.'
                    elif opponent.id == current_user.id:
                        errors['handle'] = 'You cannot challenge yourself.'
                    else:
                        level, subject, topic = parsed
                        try:
                            challenge_id = _create_challenge_for_users(
                                conn, current_user, opponent, level, subject, topic,
                            )
                        except ValueError as exc:
                            code = str(exc)
                            if code == 'blocked':
                                errors['handle'] = 'You cannot challenge this user.'
                            elif code == 'challenge_limit':
                                errors['form'] = 'Too many open challenges. Finish or wait for some to complete.'
                            else:
                                errors['topic'] = 'Quiz not available for that topic.'
                        else:
                            flash_for('challenge_detail', f'Challenge sent to @{opponent.handle}.', 'success')
                            return redirect(url_for('challenge_detail', challenge_id=challenge_id))

    return render_template(
        'challenge_new.html',
        opponent_handle=opponent_handle,
        topic_choices=topic_choices,
        errors=errors,
    )


@app.route('/challenges/<int:challenge_id>', methods=['GET', 'POST'])
@login_required
def challenge_detail(challenge_id):
    with get_db() as conn:
        challenge = get_challenge(conn, challenge_id)
    if not challenge:
        return 'Challenge not found', 404
    if user_role_in_challenge(challenge, current_user.id) is None:
        return 'Forbidden', 403

    topic_label = _topic_label(challenge['level'], challenge['subject'], challenge['topic'])
    summary = serialize_challenge(challenge, current_user.id)
    problems = challenge['problems']
    total = len(problems)

    if request.method == 'POST' and request.form.get('action') == 'submit':
        if not _validate_csrf(request.form.get('csrf_token')):
            flash_for('challenge_detail', 'Your session expired. Please try again.', 'error')
            return redirect(url_for('challenge_detail', challenge_id=challenge_id))
        if user_has_submitted(challenge, current_user.id):
            return redirect(url_for('challenge_detail', challenge_id=challenge_id))
        answers = []
        for i in range(total):
            answers.append((request.form.get(f'answer_{i}', '') or '').strip().upper()[:1])
        with get_db() as conn:
            updated, score = submit_challenge_attempt(conn, challenge_id, current_user.id, answers)
            if updated['status'] == CHALLENGE_COMPLETE:
                _notify_challenge_complete(
                    conn,
                    challenge['creator_id'],
                    challenge_id,
                    challenge['creator_handle'],
                    challenge['opponent_handle'],
                    updated['creator_score'],
                    updated['opponent_score'],
                )
                _notify_challenge_complete(
                    conn,
                    challenge['opponent_id'],
                    challenge_id,
                    challenge['creator_handle'],
                    challenge['opponent_handle'],
                    updated['creator_score'],
                    updated['opponent_score'],
                )
        flash_for('challenge_detail', f'Score recorded: {score}/{total}.', 'success')
        _note_moment(current_user.id, {'type': 'toast', 'id': f'toast:challenge:{int(challenge_id)}', 'kind': 'challenge_done',
                                       'score': int(score), 'total': int(total)})
        return redirect(url_for('challenge_detail', challenge_id=challenge_id))

    show_quiz = (
        challenge['status'] != CHALLENGE_DECLINED
        and not user_has_submitted(challenge, current_user.id)
    )
    show_head_to_head = (
        challenge['status'] == CHALLENGE_COMPLETE
        and challenge.get('creator_score') is not None
        and challenge.get('opponent_score') is not None
    )
    comparison = build_head_to_head(challenge) if show_head_to_head else None
    # E10 review fix 6: once the viewer has submitted there are no questions left, so this page may play the pending toast
    g.pb_results_page = user_has_submitted(challenge, current_user.id)
    return render_template(
        'challenge_detail.html',
        challenge=challenge,
        summary=summary,
        topic_label=topic_label,
        problems=problems,
        total=total,
        show_quiz=show_quiz,
        show_head_to_head=show_head_to_head,
        comparison=comparison,
        option_letter=_option_letter,
    )


@app.post('/challenges/<int:challenge_id>/decline')
@login_required
def challenge_decline(challenge_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('challenges_list', 'Your session expired.', 'error')
        return redirect(url_for('challenges_list'))
    with get_db() as conn:
        if decline_challenge(conn, challenge_id, current_user.id):
            flash_for('challenges_list', 'Challenge declined.', 'success')
        else:
            flash_for('challenges_list', 'Could not decline that challenge.', 'error')
    return redirect(url_for('challenges_list'))


@app.post('/study-pair/invite/<handle>')
@login_required
def study_pair_invite(handle):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('public_profile', 'Your session expired.', 'error')
        return redirect(url_for('public_profile', handle=handle))
    with get_db() as conn:
        target = get_user_by_handle(conn, handle)
        if not target or not target.is_active:
            flash_for('public_profile', 'User not found.', 'error')
        elif target.id == current_user.id:
            flash_for('public_profile', 'You cannot pair with yourself.', 'error')
        elif is_blocked(conn, current_user.id, target.id):
            flash_for('public_profile', 'You cannot invite this user.', 'error')
        else:
            try:
                pair_id = invite_study_pair(conn, current_user.id, target.id)
            except ValueError as exc:
                messages = {
                    'already_paired': 'You already have an active study buddy.',
                    'target_paired': 'That user already has a study buddy.',
                    'pending_outgoing': 'You already sent a study buddy invite.',
                    'pending_incoming': 'You have a pending invite to respond to first.',
                }
                flash_for('public_profile', messages.get(str(exc), 'Could not send invite.'), 'error')
            else:
                _notify_study_pair_invite(conn, target.id, current_user.handle, pair_id)
                flash_for('public_profile', f'Study buddy invite sent to @{target.handle}.', 'success')
    return redirect(url_for('public_profile', handle=handle))


@app.post('/study-pair/<int:pair_id>/accept')
@login_required
def study_pair_accept(pair_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('profile', 'Your session expired.', 'error')
        return redirect(url_for('profile'))
    with get_db() as conn:
        try:
            pair = accept_study_pair(conn, pair_id, current_user.id)
        except ValueError as exc:
            flash_for('profile', _study_pair_error_message(exc), 'error')
        else:
            mark_study_pair_notifications_read(conn, current_user.id, pair_id)
            flash_for('profile', 'Study buddy connected!', 'success')
    return redirect(url_for('profile'))


@app.post('/study-pair/<int:pair_id>/decline')
@login_required
def study_pair_decline(pair_id):
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('profile', 'Your session expired.', 'error')
        return redirect(url_for('profile'))
    with get_db() as conn:
        try:
            decline_study_pair(conn, pair_id, current_user.id)
        except ValueError as exc:
            flash_for('profile', _study_pair_error_message(exc), 'error')
        else:
            mark_study_pair_notifications_read(conn, current_user.id, pair_id)
            flash_for('profile', 'Invite declined.', 'success')
    return redirect(url_for('profile'))


@app.post('/study-pair/end')
@login_required
def study_pair_end():
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('profile', 'Your session expired.', 'error')
        return redirect(url_for('profile'))
    with get_db() as conn:
        if end_study_pair(conn, current_user.id):
            flash_for('profile', 'Study buddy link ended.', 'success')
    return redirect(url_for('profile'))


@app.route('/qotd', methods=['GET', 'POST'])
@login_required
def qotd_page():
    day_key = current_day_key()
    if request.method == 'POST':
        if not _validate_csrf(request.form.get('csrf_token')):
            flash_for('qotd_page', 'Your session expired.', 'error')
            return redirect(url_for('qotd_page'))
        letter = (request.form.get('answer') or '').strip().upper()[:1]
        with get_db() as conn:
            # Marked against the question the form showed, even if the pupil switched course since. A form with no
            # track was shown before tracks, with the old site-wide question (saved with no track).
            posted = request.form.get('track')
            track = LEGACY_TRACK if posted is None else _qotd_answer_track(conn, posted)
            try:
                daily = daily_question(conn, day_key=day_key, track=track)
            except ValueError:
                return 'No daily question available', 503
            correct = letter == (daily['problem'].get('correct_answer') or '').strip().upper()[:1]
            try:
                record_qotd_answer(conn, current_user.id, day_key, letter, correct,
                                   track=None if track == LEGACY_TRACK else track)
            except ValueError:
                flash_for('qotd_page', 'You already answered today.', 'error')
            else:
                # Streak only — QOTD must not count as practising this topic.
                _record_study_activity(current_user.id)
                _note_daily_answered(current_user.id, day_key, correct)
                # E10 phase 7: the Daily week strip pops today's dot once, on the page that follows this answer.
                session['qotd_pop'] = day_key
        return redirect(url_for('qotd_page'))

    popped = session.pop('qotd_pop', None) == day_key
    with get_db() as conn:
        try:
            daily, attempt = viewer_daily(conn, current_user.id, day_key=day_key)
        except ValueError:
            return 'No daily question available', 503
        track = daily_track_for(conn, current_user.id)
        week_dots = viewer_week_dots(conn, current_user.id)
        board = (request.args.get('board') or 'today').strip().lower()
        if board not in ('today', 'week'):
            board = 'today'
        if board == 'week':
            leaderboard = friend_qotd_week_leaderboard(conn, current_user.id)
            week_day_keys = qotd_window_day_keys()
        else:
            leaderboard = friend_qotd_leaderboard(conn, current_user.id, day_key)
            week_day_keys = []

    return render_template(
        'qotd.html',
        daily=daily,
        attempt=attempt,
        leaderboard=leaderboard,
        problem=daily['problem'],
        track=track,
        track_choices=track_choices(),
        board=board,
        week_day_keys=week_day_keys,
        week_dots=week_dots,
        pop_today=bool(popped and attempt),
    )


def _qotd_answer_track(conn, posted):
    """The track an answer is marked on: the one the question was shown for, else the pupil's track now."""
    posted = (posted or '').strip()
    return posted if posted in daily_tracks() else daily_track_for(conn, current_user.id)


@app.post('/qotd/track')
@login_required
def qotd_track():
    """The Daily page's course switch (docs/EURSC_MATHS_S4_S5_PLAN.md, section 18)."""
    if not _validate_csrf(request.form.get('csrf_token')):
        flash_for('qotd_page', 'Your session expired.', 'error')
        return redirect(url_for('qotd_page'))
    track = (request.form.get('track') or '').strip()
    if track not in daily_tracks():
        flash_for('qotd_page', 'Choose a course from the list.', 'error')
        return redirect(url_for('qotd_page'))
    with get_db() as conn:
        set_daily_track(conn, current_user.id, track)
        answered = get_user_attempt(conn, current_user.id, current_day_key()) is not None
    label = daily_tracks()[track]['label']
    if answered:
        flash_for('qotd_page', f'From tomorrow your question comes from {label}.', 'success')
    else:
        flash_for('qotd_page', f'Your question now comes from {label}.', 'success')
    return redirect(url_for('qotd_page'))


@app.get('/api/v1/challenges')
@login_required
def api_v1_challenges_list():
    with get_db() as conn:
        challenges = list_challenges_for_user(conn, current_user.id, limit=50)
    out = []
    for item in challenges:
        out.append(serialize_challenge(item, current_user.id))
    return jsonify({'ok': True, 'challenges': out})


@app.post('/api/v1/challenges')
@login_required
def api_v1_challenges_create():
    err, _ = _require_rate_limit('challenge_create', CHALLENGE_DAILY_LIMIT, label='challenge')
    if err:
        return err
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')
    handle = (payload.get('opponent_handle') or '').strip().lstrip('@')
    level = payload.get('level')
    subject = payload.get('subject')
    topic = payload.get('topic')
    if not handle or not level or not subject or not topic:
        return _api_error('opponent_handle, level, subject, and topic are required', 400, 'invalid_field')
    with get_db() as conn:
        opponent = get_user_by_handle(conn, handle)
        if not opponent or not opponent.is_active:
            return _api_error('User not found', 404, 'not_found')
        if opponent.id == current_user.id:
            return _api_error('Cannot challenge yourself', 400, 'invalid_field')
        try:
            challenge_id = _create_challenge_for_users(
                conn, current_user, opponent, level, subject, topic,
            )
            challenge = get_challenge(conn, challenge_id)
        except ValueError as exc:
            code = str(exc)
            if code == 'blocked':
                return _api_error('Blocked', 403, 'blocked')
            if code == 'challenge_limit':
                return _api_error('Too many open challenges', 429, 'rate_limited')
            return _api_error('Topic unavailable', 400, 'invalid_topic')
    return jsonify({
        'ok': True,
        'challenge': serialize_challenge(challenge, current_user.id),
    }), 201


@app.get('/api/v1/challenges/<int:challenge_id>')
@login_required
def api_v1_challenge_detail(challenge_id):
    with get_db() as conn:
        challenge = get_challenge(conn, challenge_id)
    if not challenge:
        return _api_error('Not found', 404, 'not_found')
    if user_role_in_challenge(challenge, current_user.id) is None:
        return _api_error('Forbidden', 403, 'forbidden')
    data = serialize_challenge(challenge, current_user.id)
    if not data['viewer_submitted'] and challenge['status'] != CHALLENGE_DECLINED:
        data['problems'] = [
            {
                'index': i,
                'question_html': p.get('question', ''),
                'options': p.get('options') or [],
                'difficulty': p.get('difficulty'),
            }
            for i, p in enumerate(challenge['problems'])
        ]
    return jsonify({'ok': True, 'challenge': data})


@app.post('/api/v1/challenges/<int:challenge_id>/submit')
@login_required
def api_v1_challenge_submit(challenge_id):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')
    answers = payload.get('answers')
    if not isinstance(answers, list):
        return _api_error('answers must be an array', 400, 'invalid_field')
    with get_db() as conn:
        challenge = get_challenge(conn, challenge_id)
        if not challenge:
            return _api_error('Not found', 404, 'not_found')
        try:
            updated, score = submit_challenge_attempt(
                conn, challenge_id, current_user.id, answers,
            )
        except ValueError as exc:
            code = str(exc)
            if code == 'forbidden':
                return _api_error('Forbidden', 403, 'forbidden')
            if code == 'already_submitted':
                return _api_error('Already submitted', 409, 'already_submitted')
            if code == 'declined':
                return _api_error('Challenge declined', 410, 'declined')
            return _api_error('Not found', 404, 'not_found')
        if updated['status'] == CHALLENGE_COMPLETE:
            _notify_challenge_complete(
                conn,
                challenge['creator_id'],
                challenge_id,
                challenge['creator_handle'],
                challenge['opponent_handle'],
                updated['creator_score'],
                updated['opponent_score'],
            )
            _notify_challenge_complete(
                conn,
                challenge['opponent_id'],
                challenge_id,
                challenge['creator_handle'],
                challenge['opponent_handle'],
                updated['creator_score'],
                updated['opponent_score'],
            )
    _note_moment(current_user.id, {'type': 'toast', 'id': f'toast:challenge:{int(challenge_id)}', 'kind': 'challenge_done',
                                   'score': int(score), 'total': len(challenge['problems'])})
    return jsonify({
        'ok': True,
        'score': score,
        'total': len(challenge['problems']),
        'challenge': serialize_challenge(updated, current_user.id),
    })


@app.post('/api/v1/challenges/<int:challenge_id>/decline')
@login_required
def api_v1_challenge_decline(challenge_id):
    with get_db() as conn:
        if not decline_challenge(conn, challenge_id, current_user.id):
            return _api_error('Cannot decline', 400, 'invalid_state')
    return jsonify({'ok': True})


@app.get('/api/v1/me/study-pair')
@login_required
def api_v1_me_study_pair():
    with get_db() as conn:
        active = get_active_study_pair(conn, current_user.id)
        invites = list_pending_study_pair_invites(conn, current_user.id)
        recap = buddy_weekly_recap(conn, current_user.id)
    return jsonify({
        'ok': True,
        'study_pair': serialize_study_pair(active, current_user.id) if active else None,
        'pending_invites': [
            {
                'id': row['id'],
                'from_handle': row['invited_by_handle'],
                'created_at': row['created_at'],
            }
            for row in invites
        ],
        'buddy_recap': recap,
    })


@app.post('/api/v1/study-pairs/invite')
@login_required
def api_v1_study_pair_invite():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')
    handle = (payload.get('handle') or '').strip().lstrip('@')
    if not handle:
        return _api_error('handle is required', 400, 'invalid_field')
    with get_db() as conn:
        target = get_user_by_handle(conn, handle)
        if not target or not target.is_active:
            return _api_error('User not found', 404, 'not_found')
        if target.id == current_user.id:
            return _api_error('Cannot invite yourself', 400, 'invalid_field')
        if is_blocked(conn, current_user.id, target.id):
            return _api_error('Blocked', 403, 'blocked')
        try:
            pair_id = invite_study_pair(conn, current_user.id, target.id)
        except ValueError as exc:
            return _api_error(str(exc).replace('_', ' '), 409, str(exc))
        _notify_study_pair_invite(conn, target.id, current_user.handle, pair_id)
    return jsonify({'ok': True, 'pair_id': pair_id}), 201


@app.post('/api/v1/study-pairs/<int:pair_id>/accept')
@login_required
def api_v1_study_pair_accept(pair_id):
    with get_db() as conn:
        try:
            pair = accept_study_pair(conn, pair_id, current_user.id)
        except ValueError as exc:
            return _study_pair_api_error(exc)
        mark_study_pair_notifications_read(conn, current_user.id, pair_id)
    return jsonify({'ok': True, 'study_pair': serialize_study_pair(pair, current_user.id)})


@app.post('/api/v1/study-pairs/<int:pair_id>/decline')
@login_required
def api_v1_study_pair_decline(pair_id):
    with get_db() as conn:
        try:
            decline_study_pair(conn, pair_id, current_user.id)
        except ValueError as exc:
            return _study_pair_api_error(exc)
        mark_study_pair_notifications_read(conn, current_user.id, pair_id)
    return jsonify({'ok': True})


@app.delete('/api/v1/me/study-pair')
@login_required
def api_v1_study_pair_end():
    with get_db() as conn:
        if not end_study_pair(conn, current_user.id):
            return _api_error('No active study pair', 404, 'not_found')
    return jsonify({'ok': True})


def _qotd_json(daily, attempt):
    problem = daily['problem']
    body = {
        'ok': True,
        'day_key': daily['day_key'],
        'track': daily.get('track'),
        'track_label': daily.get('track_label') or '',
        'level': daily['level'],
        'subject': daily['subject'],
        'topic': daily['topic'],
        'topic_name': daily['topic_name'],
        'difficulty': problem.get('difficulty') or 'difficult',
        'question_html': problem.get('question', ''),
        'options': problem.get('options') or [],
        'answered': attempt is not None,
        'correct': bool(attempt['correct']) if attempt else None,
        'your_answer': attempt['answer'] if attempt else None,
    }
    if attempt:
        body['correct_answer'] = (problem.get('correct_answer') or '').strip().upper()[:1]
        body['solution_html'] = _render_problem_field(problem.get('solution'))
        hint = _render_problem_field(problem.get('hint'))
        if hint:
            body['hint_html'] = hint
    return body


@app.get('/api/v1/qotd/today')
@login_required
def api_v1_qotd_today():
    day_key = current_day_key()
    try:
        with get_db() as conn:
            daily, attempt = viewer_daily(conn, current_user.id, day_key=day_key)
    except ValueError:
        return _api_error('No question today', 503, 'unavailable')
    return jsonify(_qotd_json(daily, attempt))


@app.post('/api/v1/qotd/today/answer')
@login_required
def api_v1_qotd_answer():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _api_error('Request body must be a JSON object', 400, 'invalid_json')
    letter = (payload.get('answer') or '').strip().upper()[:1]
    if not letter:
        return _api_error('answer is required', 400, 'invalid_field')
    day_key = current_day_key()
    posted_track = payload.get('track')
    try:
        with get_db() as conn:
            # optional 'track': the one /api/v1/qotd/today gave, so a course switch in between changes nothing
            track = _qotd_answer_track(conn, posted_track if isinstance(posted_track, str) else None)
            daily = daily_question(conn, day_key=day_key, track=track)
    except ValueError:
        return _api_error('No question today', 503, 'unavailable')
    problem = daily['problem']
    correct_answer = (problem.get('correct_answer') or '').strip().upper()[:1]
    correct = letter == correct_answer
    with get_db() as conn:
        try:
            record_qotd_answer(conn, current_user.id, day_key, letter, correct, track=track)
        except ValueError:
            return _api_error('Already answered today', 409, 'already_answered')
    _record_study_activity(current_user.id)
    _note_daily_answered(current_user.id, day_key, correct)
    with get_db() as conn:
        attempt = get_user_attempt(conn, current_user.id, day_key)
    body = _qotd_json(daily, attempt)
    body['correct'] = correct
    body['correct_answer'] = correct_answer
    return jsonify(body)


@app.get('/api/v1/qotd/today/leaderboard')
@login_required
def api_v1_qotd_leaderboard():
    day_key = current_day_key()
    with get_db() as conn:
        board = friend_qotd_leaderboard(conn, current_user.id, day_key)
    return jsonify({'ok': True, 'day_key': day_key, 'leaderboard': board})


@app.get('/api/v1/qotd/week/leaderboard')
@login_required
def api_v1_qotd_week_leaderboard():
    try:
        days = min(max(int(request.args.get('days', 7)), 1), 31)
    except (TypeError, ValueError):
        days = 7
    end_day = (request.args.get('end_day') or '').strip() or None
    if end_day:
        try:
            date.fromisoformat(end_day)
        except ValueError:
            return _api_error('end_day must be YYYY-MM-DD', 400, 'invalid_field')
    day_keys = qotd_window_day_keys(days=days, end_day=end_day)
    with get_db() as conn:
        leaderboard = friend_qotd_week_leaderboard(
            conn,
            current_user.id,
            days=days,
            end_day=end_day,
        )
    return jsonify({'ok': True, 'day_keys': day_keys, 'leaderboard': leaderboard})


if __name__ == "__main__":
    # Never run the dev server against the ephemeral smoke DB.
    os.environ.pop("PB_TESTING", None)
    os.environ.pop("PB_TEST_DB_PATH", None)

    debug = os.environ.get("FLASK_DEBUG", "0").strip() in ("1", "true", "True")
    host = os.environ.get("FLASK_RUN_HOST", "127.0.0.1").strip() or "127.0.0.1"
    port = int(os.environ.get("FLASK_RUN_PORT", "5001"))
    url = f"http://{host}:{port}"
    print(f"Problem Bank running at {url}  (buddy embed v4 — use this URL, not :5000)")
    print(f"  Repo: {_ROOT}")
    print("  Settings > Appearance (theme) is in this tree; restart here after git pull.")
    if os.environ.get('PB_TESTING') == '1':
        print('  WARNING: PB_TESTING=1 — using ephemeral DB, not data/quicktest.db')
    else:
        print(f"  Database: {_db_path()}")
    app.run(debug=debug, host=host, port=port)
