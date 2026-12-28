interface Env {
  TURNSTILE_SECRET_KEY?: string;
  GAS_WEBHOOK_URL?: string;
  GAS_WEBHOOK_SECRET?: string;
}

interface TurnstileResponse {
  success: boolean;
  'error-codes'?: string[];
}

const JSON_HEADERS = {
  'Content-Type': 'application/json; charset=utf-8',
};

function json(data: Record<string, unknown>, status = 200): Response {
  return new Response(JSON.stringify(data), { status, headers: JSON_HEADERS });
}

function msg(isJa: boolean, ja: string, en: string): string {
  return isJa ? ja : en;
}

export const onRequestPost = async (context: {
  request: Request;
  env: Env;
}): Promise<Response> => {
  const { request, env } = context;

  let formData: FormData;
  try {
    formData = await request.formData();
  } catch {
    return json({ ok: false, error: 'Invalid request format.' }, 400);
  }

  const isJa = String(formData.get('lang') ?? 'en').trim() === 'ja';

  // 1. Honeypot check (silently accept bots without delivering email)
  const honeypot = String(formData.get('company_website') ?? '').trim();
  if (honeypot.length > 0) {
    return json({ ok: true });
  }

  // 2. Validate fields
  const rawSubject = String(formData.get('subject') ?? '').trim().slice(0, 188);
  const name = String(formData.get('name') ?? '').trim().slice(0, 120);
  const organization = String(formData.get('organization') ?? '').trim().slice(0, 150);
  const email = String(formData.get('email') ?? '').trim().slice(0, 200);
  const referenceUrl = String(formData.get('reference_url') ?? '').trim().slice(0, 500);
  const message = String(formData.get('message') ?? '').trim().slice(0, 5000);
  const noSales = formData.get('no_sales');
  const turnstileToken = String(formData.get('cf-turnstile-response') ?? '').trim();

  if (!rawSubject || !name || !email || !message) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          '必須項目（件名・お名前・メールアドレス・お問い合わせ内容）を入力してください。',
          'Please fill in all required fields (subject, name, email, and message).',
        ),
      },
      400,
    );
  }

  if (!noSales) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          '営業・勧誘目的ではないことの確認にチェックを入れてください。',
          'Please confirm this message is not unsolicited sales or solicitation.',
        ),
      },
      400,
    );
  }

  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          '有効なメールアドレスを入力してください。',
          'Please enter a valid email address.',
        ),
      },
      400,
    );
  }

  if (referenceUrl && !/^https?:\/\//i.test(referenceUrl)) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          '参考 URL は http:// または https:// で始まる形式で入力してください。',
          'Reference URL must start with http:// or https://.',
        ),
      },
      400,
    );
  }

  // 3. Verify Cloudflare Turnstile token
  if (!env.TURNSTILE_SECRET_KEY) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          'サーバー側の Turnstile 設定が未完了です。',
          'Server-side Turnstile verification is not configured.',
        ),
      },
      503,
    );
  }

  if (!turnstileToken) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          'ボット対策の確認を完了してから送信してください。',
          'Please complete the bot protection check before submitting.',
        ),
      },
      400,
    );
  }

  const clientIp = request.headers.get('CF-Connecting-IP') ?? '';
  const verifyBody = new URLSearchParams({
    secret: env.TURNSTILE_SECRET_KEY,
    response: turnstileToken,
  });
  if (clientIp) {
    verifyBody.set('remoteip', clientIp);
  }

  const verifyRes = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
    method: 'POST',
    body: verifyBody,
  });

  const verifyJson = (await verifyRes.json()) as TurnstileResponse;
  if (!verifyJson.success) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          'ボット対策の検証に失敗しました。ページを再読み込みして再度お試しください。',
          'Bot verification failed. Please reload the page and try again.',
        ),
      },
      403,
    );
  }

  // 4. Forward verified inquiry to existing Furukawa Kikaku GAS mailer webhook
  if (!env.GAS_WEBHOOK_URL || !env.GAS_WEBHOOK_SECRET) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          '通知先の接続設定が未完了です。直接 info@furukawakikaku.jp までご連絡ください。',
          'Mail delivery is not configured yet. Please email info@furukawakikaku.jp directly.',
        ),
      },
      503,
    );
  }

  const subject = `[ARLE.cc] ${rawSubject}`;
  const gasRes = await fetch(env.GAS_WEBHOOK_URL, {
    method: 'POST',
    headers: {
      'Content-Type': 'text/plain; charset=utf-8',
    },
    redirect: 'follow',
    body: JSON.stringify({
      token: env.GAS_WEBHOOK_SECRET,
      subject,
      name,
      organization,
      email,
      referenceUrl,
      message,
    }),
  });

  if (!gasRes.ok) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          '通知メールの送信処理でエラーが発生しました。時間をおいて再度お試しください。',
          'An error occurred while sending your message. Please try again later.',
        ),
      },
      502,
    );
  }

  let gasJson: { ok?: boolean; error?: string } = {};
  try {
    gasJson = (await gasRes.json()) as { ok?: boolean; error?: string };
  } catch {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          '通知先から正しい応答を受け取れませんでした。時間をおいて再度お試しください。',
          'Unexpected response from the mail service. Please try again later.',
        ),
      },
      502,
    );
  }

  if (!gasJson.ok) {
    return json(
      {
        ok: false,
        error: msg(
          isJa,
          '通知メールの送信に失敗しました。直接 info@furukawakikaku.jp までご連絡ください。',
          'Failed to send your message. Please email info@furukawakikaku.jp directly.',
        ),
      },
      502,
    );
  }

  return json({ ok: true });
};
