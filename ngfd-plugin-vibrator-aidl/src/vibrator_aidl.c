#include <stdlib.h>
#include <string.h>
#include <glib.h>
#include <gbinder.h>
#include <ngf/plugin.h>
#include <ngf/haptic.h>
#include <ngf/log.h>

N_PLUGIN_NAME("vibrator-aidl")
N_PLUGIN_DESCRIPTION("Haptic feedback using Android AIDL IVibrator via libgbinder")
N_PLUGIN_VERSION("0.1.0")

#define BINDER_DEV "/dev/binder"
#define VIBR_SVC   "android.hardware.vibrator.IVibrator/default"
#define VIBR_IFACE "android.hardware.vibrator.IVibrator"
#define VIBR_CB    "android.hardware.vibrator.IVibratorCallback"

#define TX_OFF 2
#define TX_ON  3

typedef enum {
    STEP_ON = 0,
    STEP_PAUSE
} VibStepType;

typedef struct {
    VibStepType type;
    guint ms;
} VibStep;

typedef struct {
    GArray *steps;
    gint repeat_count; /* -1 = forever */
} VibSequence;

typedef struct {
    GHashTable *effects;
    GHashTable *req_seqs;
    GBinderServiceManager *sm;
    GBinderLocalObject *cb;
    GBinderClient *client;
    NSinkInterface *active_iface;
    NRequest *active_req;
    VibSequence *active_seq;
    guint step_idx;
    gint repeat_left;
    guint timer_id;
} VibCtx;

static VibCtx *g_ctx = NULL;

static GBinderLocalReply *vibr_cb_handler(
    GBinderLocalObject *obj,
    GBinderRemoteRequest *req,
    guint code,
    guint flags,
    int *status,
    void *user_data)
{
    (void)req;
    (void)code;
    (void)user_data;
    if (status)
        *status = GBINDER_STATUS_OK;
    if (flags & GBINDER_TX_FLAG_ONEWAY)
        return NULL;
    return gbinder_local_object_new_reply(obj);
}

static void vibr_disconnect(VibCtx *ctx)
{
    if (ctx->client) {
        gbinder_client_unref(ctx->client);
        ctx->client = NULL;
    }
    if (ctx->cb) {
        gbinder_local_object_drop(ctx->cb);
        ctx->cb = NULL;
    }
    if (ctx->sm) {
        gbinder_servicemanager_unref(ctx->sm);
        ctx->sm = NULL;
    }
}

static gboolean vibr_ensure_connected(VibCtx *ctx)
{
    GBinderRemoteObject *remote = NULL;
    int status = 0;

    if (ctx->client && ctx->cb)
        return TRUE;

    vibr_disconnect(ctx);

    ctx->sm = gbinder_servicemanager_new(BINDER_DEV);
    if (!ctx->sm) {
        N_WARNING("vibrator-aidl: failed to open %s", BINDER_DEV);
        return FALSE;
    }

    remote = gbinder_servicemanager_get_service_sync(ctx->sm, VIBR_SVC, &status);
    if (!remote) {
        N_WARNING("vibrator-aidl: service %s unavailable (status=%d)", VIBR_SVC, status);
        vibr_disconnect(ctx);
        return FALSE;
    }

    ctx->cb = gbinder_servicemanager_new_local_object(ctx->sm, VIBR_CB, vibr_cb_handler, NULL);
    ctx->client = gbinder_client_new(remote, VIBR_IFACE);
    if (!ctx->cb || !ctx->client) {
        N_WARNING("vibrator-aidl: failed to initialize gbinder client/callback");
        vibr_disconnect(ctx);
        return FALSE;
    }
    return TRUE;
}

static gboolean vibr_call_on(VibCtx *ctx, guint ms)
{
    int attempt;
    if (ms == 0)
        return TRUE;
    for (attempt = 0; attempt < 2; attempt++) {
        GBinderLocalRequest *req;
        GBinderRemoteReply *reply;
        int status = -1;
        gint32 ex = 0;

        if (!vibr_ensure_connected(ctx))
            return FALSE;

        req = gbinder_client_new_request(ctx->client);
        gbinder_local_request_append_int32(req, (guint32)ms);
        gbinder_local_request_append_local_object(req, ctx->cb);
        reply = gbinder_client_transact_sync_reply(ctx->client, TX_ON, req, &status);
        gbinder_local_request_unref(req);

        if (reply) {
            gbinder_remote_reply_read_int32(reply, &ex);
            gbinder_remote_reply_unref(reply);
        }
        if (status == GBINDER_STATUS_OK && ex == 0)
            return TRUE;

        N_WARNING("vibrator-aidl: IVibrator.on(%u) failed (status=%d, ex=%d)", ms, status, ex);
        vibr_disconnect(ctx);
    }
    return FALSE;
}

static void vibr_call_off(VibCtx *ctx)
{
    GBinderLocalRequest *req;
    GBinderRemoteReply *reply;
    int status = -1;

    if (!ctx->client)
        return;

    req = gbinder_client_new_request(ctx->client);
    reply = gbinder_client_transact_sync_reply(ctx->client, TX_OFF, req, &status);
    gbinder_local_request_unref(req);
    if (reply)
        gbinder_remote_reply_unref(reply);
    if (status != GBINDER_STATUS_OK)
        vibr_disconnect(ctx);
}

static void vib_seq_free(gpointer ptr)
{
    VibSequence *seq = (VibSequence *)ptr;
    if (!seq)
        return;
    if (seq->steps)
        g_array_free(seq->steps, TRUE);
    g_free(seq);
}

static VibSequence *parse_sequence(const char *str)
{
    gchar **tokens;
    VibSequence *seq;
    int i;

    if (!str || !*str)
        return NULL;

    seq = g_new0(VibSequence, 1);
    seq->steps = g_array_new(FALSE, FALSE, sizeof(VibStep));
    seq->repeat_count = 0;

    tokens = g_strsplit(str, ",", -1);
    for (i = 0; tokens[i] != NULL; i++) {
        gchar *tok = g_strstrip(tokens[i]);
        if (g_str_has_prefix(tok, "on=")) {
            guint ms = (guint)atoi(tok + 3);
            if (ms > 0) {
                VibStep st = { STEP_ON, ms };
                g_array_append_val(seq->steps, st);
            }
        } else if (g_str_has_prefix(tok, "pause=")) {
            guint ms = (guint)atoi(tok + 6);
            if (ms > 0) {
                VibStep st = { STEP_PAUSE, ms };
                g_array_append_val(seq->steps, st);
            }
        } else if (g_str_has_prefix(tok, "repeat=")) {
            const char *v = tok + 7;
            if (g_strcmp0(v, "forever") == 0)
                seq->repeat_count = -1;
            else
                seq->repeat_count = atoi(v);
        }
    }
    g_strfreev(tokens);

    if (seq->steps->len == 0) {
        vib_seq_free(seq);
        return NULL;
    }
    return seq;
}

static void load_effects(VibCtx *ctx, const NProplist *params)
{
    const char *list_str;
    gchar **names;
    int i;

    if (!params)
        return;

    list_str = n_proplist_get_string(params, "EFFECT_LIST");
    if (!list_str) {
        N_WARNING("vibrator-aidl: no EFFECT_LIST in config");
        return;
    }

    names = g_strsplit(list_str, ",", -1);
    for (i = 0; names[i] != NULL; i++) {
        gchar *name = g_strstrip(names[i]);
        const char *seq_str = n_proplist_get_string(params, name);
        VibSequence *seq = parse_sequence(seq_str);
        if (seq)
            g_hash_table_replace(ctx->effects, g_strdup(name), seq);
    }
    g_strfreev(names);
}

static void cancel_active(VibCtx *ctx, gboolean send_complete)
{
    if (ctx->timer_id) {
        g_source_remove(ctx->timer_id);
        ctx->timer_id = 0;
    }
    vibr_call_off(ctx);
    if (ctx->active_req) {
        NRequest *req = ctx->active_req;
        NSinkInterface *iface = ctx->active_iface;
        ctx->active_req = NULL;
        ctx->active_iface = NULL;
        ctx->active_seq = NULL;
        if (send_complete && iface)
            n_sink_interface_complete(iface, req);
    }
}

static gboolean step_timeout_cb(gpointer userdata);

static void run_next_step(VibCtx *ctx)
{
    VibSequence *seq = ctx->active_seq;
    VibStep st;

    if (!seq || !ctx->active_req)
        return;

    if (ctx->step_idx >= seq->steps->len) {
        if (ctx->repeat_left == -1) {
            ctx->step_idx = 0;
        } else if (ctx->repeat_left > 0) {
            ctx->repeat_left--;
            ctx->step_idx = 0;
        } else {
            NRequest *done_req = ctx->active_req;
            NSinkInterface *done_iface = ctx->active_iface;
            vibr_call_off(ctx);
            ctx->active_req = NULL;
            ctx->active_iface = NULL;
            ctx->active_seq = NULL;
            g_hash_table_remove(ctx->req_seqs, done_req);
            if (done_iface && done_req)
                n_sink_interface_complete(done_iface, done_req);
            return;
        }
    }

    st = g_array_index(seq->steps, VibStep, ctx->step_idx);
    ctx->step_idx++;

    if (st.type == STEP_ON)
        vibr_call_on(ctx, st.ms);
    else
        vibr_call_off(ctx);

    ctx->timer_id = g_timeout_add(st.ms, step_timeout_cb, ctx);
}

static gboolean step_timeout_cb(gpointer userdata)
{
    VibCtx *ctx = (VibCtx *)userdata;
    ctx->timer_id = 0;
    run_next_step(ctx);
    return G_SOURCE_REMOVE;
}

static int sink_initialize(NSinkInterface *iface)
{
    n_sink_interface_set_userdata(iface, g_ctx);
    vibr_ensure_connected(g_ctx);
    return TRUE;
}

static void sink_shutdown(NSinkInterface *iface)
{
    VibCtx *ctx = (VibCtx *)n_sink_interface_get_userdata(iface);
    if (!ctx)
        return;
    cancel_active(ctx, FALSE);
    g_hash_table_remove_all(ctx->req_seqs);
    vibr_disconnect(ctx);
}

static int sink_can_handle(NSinkInterface *iface, NRequest *request)
{
    return n_haptic_can_handle(iface, request);
}

static int sink_prepare(NSinkInterface *iface, NRequest *request)
{
    VibCtx *ctx = (VibCtx *)n_sink_interface_get_userdata(iface);
    const char *eff = n_haptic_effect_for_request(request);
    const NProplist *props = n_request_get_properties(request);
    VibSequence *seq = NULL;
    VibSequence *owned = NULL;

    if (eff)
        seq = (VibSequence *)g_hash_table_lookup(ctx->effects, eff);

    if (!seq && props && n_proplist_has_key(props, "haptic.duration")) {
        gint dur = n_proplist_get_int(props, "haptic.duration");
        if (dur <= 0)
            dur = (gint)n_proplist_get_uint(props, "haptic.duration");
        if (dur > 0) {
            VibStep st = { STEP_ON, (guint)dur };
            owned = g_new0(VibSequence, 1);
            owned->steps = g_array_new(FALSE, FALSE, sizeof(VibStep));
            g_array_append_val(owned->steps, st);
            seq = owned;
        }
    }

    if (!seq)
        seq = (VibSequence *)g_hash_table_lookup(ctx->effects, N_HAPTIC_EFFECT_DEFAULT);

    if (!seq) {
        n_sink_interface_fail(iface, request);
        return FALSE;
    }

    if (!owned) {
        owned = g_new0(VibSequence, 1);
        owned->repeat_count = seq->repeat_count;
        owned->steps = g_array_sized_new(FALSE, FALSE, sizeof(VibStep), seq->steps->len);
        g_array_append_vals(owned->steps, seq->steps->data, seq->steps->len);
    }

    g_hash_table_replace(ctx->req_seqs, request, owned);
    n_sink_interface_synchronize(iface, request);
    return TRUE;
}

static int sink_play(NSinkInterface *iface, NRequest *request)
{
    VibCtx *ctx = (VibCtx *)n_sink_interface_get_userdata(iface);
    VibSequence *seq = (VibSequence *)g_hash_table_lookup(ctx->req_seqs, request);

    if (!seq)
        return FALSE;

    if (ctx->active_req && ctx->active_req != request) {
        NRequest *prev = ctx->active_req;
        cancel_active(ctx, TRUE);
        g_hash_table_remove(ctx->req_seqs, prev);
    } else if (ctx->timer_id) {
        g_source_remove(ctx->timer_id);
        ctx->timer_id = 0;
    }

    ctx->active_iface = iface;
    ctx->active_req = request;
    ctx->active_seq = seq;
    ctx->step_idx = 0;
    ctx->repeat_left = seq->repeat_count;
    run_next_step(ctx);
    return TRUE;
}

static int sink_pause(NSinkInterface *iface, NRequest *request)
{
    VibCtx *ctx = (VibCtx *)n_sink_interface_get_userdata(iface);
    if (ctx->active_req == request)
        cancel_active(ctx, FALSE);
    return TRUE;
}

static void sink_stop(NSinkInterface *iface, NRequest *request)
{
    VibCtx *ctx = (VibCtx *)n_sink_interface_get_userdata(iface);
    if (ctx->active_req == request)
        cancel_active(ctx, FALSE);
    g_hash_table_remove(ctx->req_seqs, request);
}

static const NSinkInterfaceDecl decl = {
    .name       = "vibrator-aidl",
    .type       = N_SINK_INTERFACE_TYPE_VIBRATOR,
    .initialize = sink_initialize,
    .shutdown   = sink_shutdown,
    .can_handle = sink_can_handle,
    .prepare    = sink_prepare,
    .play       = sink_play,
    .pause      = sink_pause,
    .stop       = sink_stop
};

N_PLUGIN_LOAD(plugin)
{
    g_ctx = g_new0(VibCtx, 1);
    g_ctx->effects = g_hash_table_new_full(g_str_hash, g_str_equal, g_free, vib_seq_free);
    g_ctx->req_seqs = g_hash_table_new_full(g_direct_hash, g_direct_equal, NULL, vib_seq_free);
    load_effects(g_ctx, n_plugin_get_params(plugin));
    n_plugin_set_userdata(plugin, g_ctx);
    n_plugin_register_sink(plugin, &decl);
    return TRUE;
}

N_PLUGIN_UNLOAD(plugin)
{
    VibCtx *ctx = (VibCtx *)n_plugin_get_userdata(plugin);
    if (ctx) {
        cancel_active(ctx, FALSE);
        vibr_disconnect(ctx);
        g_hash_table_destroy(ctx->req_seqs);
        g_hash_table_destroy(ctx->effects);
        g_free(ctx);
        if (g_ctx == ctx)
            g_ctx = NULL;
    }
}
