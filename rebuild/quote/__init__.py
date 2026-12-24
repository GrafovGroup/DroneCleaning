"""Bilingual, progressively enhanced request form with optional Formspree delivery."""
from html import escape
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
OPTIONS = json.loads((BASE / 'options.json').read_text(encoding='utf-8'))


# Inline linework also labels the active cleaning surfaces on the live elevation.
SURFACE = {
    'window-cleaning': '<path d="M4 4h16v16H4zM12 4v16M4 12h16"/>',
    'solar-panel-cleaning': '<path d="M5 4h14l3 12H2zM4 10h16M10 4 8 16M14 4l2 12M12 16v4M8 20h8"/>',
    'building-facade': '<path d="M2 21h20M5 21V5l10-3v19m0-12h5v12M9 8h2m-2 4h2m-2 4h2"/>',
    'pressure-washing': '<path d="m2 6 9 6-2 3-7-5m7 5-2 5-3-1 2-6m5-1 3-1m3-2 4-2m-4 5h5m-5 3 4 2"/>',
    'roof-cleaning': '<path d="M2 12 12 3l10 9M4 11v10h16V11M6 13h12M6 17h12"/>',
    'gutter-cleaning': '<path d="M3 4h18v4h-6v10l-3 3-3-3V8H3zM6 8h12"/>',
    'multiple-services': '<circle cx="12" cy="12" r="9"/><path d="M9 9a3 3 0 1 1 5 2.2C12.5 12 12 12.8 12 14m0 3h.1"/>',
}
ARROW = '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 12h17m-7-7 7 7-7 7"/></svg>'


def render(fr: bool, delivery: bool = False) -> str:
    def t(en, french):
        return french if fr else en

    def label(key, pair):
        return f'<label for="rq-{key}">{escape(t(*pair))}</label>'

    def field(key, pair, attrs='', required=True, extra=''):
        mark = '' if required else f'<span class="rq-hint">{t("Optional", "Facultatif")}</span>'
        return f'''<div class="rq-field" {extra}><div>{label(key, pair)}{mark}</div>
        <input id="rq-{key}" name="{key}" {attrs} {"required" if required else ""}>
        <small id="rq-error-{key}" class="rq-error"></small></div>'''

    def dropdown(key, pair):
        choices = ''.join(f'<option value="{k}">{escape(t(*text))}</option>' for k, text in OPTIONS[key].items())
        return f'''<div class="rq-field">{label(key, pair)}<select id="rq-{key}" name="{key}" required>
        <option value="">{t("Select…", "Choisir…")}</option>{choices}</select>
        <small id="rq-error-{key}" class="rq-error"></small></div>'''

    def choice(key, pair):
        return f'''<label class="rq-choice"><input type="checkbox" name="service" value="{key}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.6" aria-hidden="true">{SURFACE[key]}</svg>
        <span>{escape(t(*pair))}</span></label>'''

    def intent(quote, operator):
        return f'<span data-for="quote">{escape(quote)}</span><span data-for="operator" hidden>{escape(operator)}</span>'

    privacy = t('/privacy', '/fr/confidentialite')
    services = ''.join(choice(k, pair) for k, pair in OPTIONS['service'].items())
    preview = t('Local preview. Use sample details. Nothing will be sent.',
                'Aperçu local. Utilisez des données fictives. Rien ne sera envoyé.')
    policy = t('When you send, Formspree receives these details to forward to our team.',
               'À l’envoi, Formspree reçoit ces renseignements pour les transmettre à notre équipe.')
    email = 'info@dronerentals.ca'
    contact = f'<a class="rq-link" href="mailto:{email}">{email}</a>' if delivery else email
    display = 'configured' if delivery else 'preview'
    return f'''
<section class="rq" data-quote data-delivery="{display}" data-locale="{t('en','fr')}">
  <div class="wrap">
    <div class="rq-title">
      <p class="eyebrow">{intent(t("Project enquiry","Votre projet"), t("Operator network","Réseau de pilotes"))}</p>
      <h1 tabindex="-1">{intent(t("Request a quote","Demander une soumission"),t("Apply as an operator","Poser ma candidature"))}</h1>
      <p>{intent(t("Choose what needs cleaning. We’ll use your site details to assess access and prepare a quote.",
                    "Indiquez les surfaces à nettoyer. Les détails du site nous aideront à évaluer l’accès et à préparer une soumission."),
                t("Tell us where you work and what your team can handle. We’ll review your experience before discussing any project.",
                  "Précisez votre territoire et les compétences de votre équipe. Nous examinerons votre expérience avant de discuter d’un projet."))}</p>
    </div>
    <div class="rq-grid">
      <div class="rq-work">
        <div class="rq-trail">
          <ol aria-label="{t('Request steps','Étapes de la demande')}">
            <li aria-current="step"><b>1</b> {t("Details","Détails")}</li>
            <li><b>2</b> {t("Review","Vérification")}</li>
          </ol>
          <button class="rq-link" type="button" data-clear hidden>{t("Clear draft","Effacer le brouillon")}</button>
        </div>
        <p class="rq-preview" data-preview {"hidden" if delivery else ""}>{preview}</p>
        <div class="rq-warning" role="alert" data-storage hidden>{t("Draft storage is unavailable. Keep this tab open and copy your information before leaving.", "Le stockage du brouillon est indisponible. Gardez cet onglet ouvert et copiez vos renseignements avant de quitter.")}</div>
        <p class="rq-help rq-fallback" data-fallback>{t("To request a quote or apply as an operator without JavaScript, email", "Pour demander une soumission ou poser votre candidature sans JavaScript, écrivez à")} {contact}.</p>
        <form method="dialog" data-entry novalidate>
          <div data-for="quote">
            <fieldset>
              <legend>{t("What needs cleaning?", "Quelles surfaces faut-il nettoyer?")}</legend>
              <p class="rq-help">{t("Choose all that apply.", "Sélectionnez toutes les options qui conviennent.")}</p>
              <div class="rq-choices">{services}</div>
              <small id="rq-error-service" class="rq-error"></small>
            </fieldset>
          </div>
          <div class="rq-pair">
            {dropdown('city', ('City', 'Ville'))}
            <div data-for="quote">{dropdown('buildingType', ('Property type', 'Type de bâtiment'))}</div>
            {field("company",("Business or team","Entreprise ou équipe"),'maxlength="120" autocomplete="organization"',False,'data-for="operator" hidden')}
          </div>
          {field("otherCity",("City and province or territory","Ville et province ou territoire"),'maxlength="100" autocomplete="address-level2"',True,'data-other hidden')}
          <div class="rq-pair" data-for="quote">
            {field("floors",("Storeys","Étages"),'type="number" inputmode="numeric" min="1" max="250" step="1"',False)}
            {field("area",("Area to clean (ft²)","Surface à nettoyer (pi²)"),'type="number" inputmode="numeric" min="1" max="100000000" step="1"',False)}
          </div>
          <div class="rq-field">
            <div><label for="rq-notes">{intent(t("Site notes","Détails du site"), t("Experience and equipment","Expérience et équipement"))}</label>
              <span data-for="quote" class="rq-hint">{t("Optional","Facultatif")}</span></div>
            <p id="rq-note-help" class="rq-help">{intent(t("Mention the finish, access limits or preferred dates. Leave out entry codes.", "Précisez le revêtement, les contraintes d’accès ou les dates souhaitées. Omettez les codes d’entrée."),
                 t("Describe your service area, pilot training and cleaning systems. Omit licence numbers.", "Décrivez votre territoire, votre formation de pilote et vos systèmes de nettoyage. Omettez les numéros de licence."))}</p>
            <textarea id="rq-notes" name="notes" rows="3" maxlength="2000" aria-describedby="rq-note-help"></textarea>
            <small id="rq-error-notes" class="rq-error"></small>
          </div>
          <fieldset>
            <legend>{t("How can we reach you?", "Comment vous joindre?")}</legend>
            {field("name",("Full name","Nom complet"),'autocomplete="name" maxlength="100"')}
            <div class="rq-pair">
              {field("email",("Email address","Courriel"),'type="email" autocomplete="email" maxlength="254"')}
              {field("phone",("Phone","Téléphone"),'type="tel" autocomplete="tel" maxlength="32"',False)}
            </div>
          </fieldset>
          <div class="rq-check" aria-hidden="true"><label>{t("Leave empty","Laisser vide")}<input name="website" tabindex="-1" autocomplete="off"></label></div>
          <div class="rq-actions">
            <button class="btn rq-primary" type="submit" data-review disabled>{t("Review details","Vérifier les détails")} {ARROW}</button>
            <p>{t("Drafts stay in this tab. You can edit everything before sending.", "Le brouillon reste dans cet onglet. Vous pourrez tout modifier avant l’envoi.")}</p>
          </div>
        </form>
        <section class="rq-review" data-review-panel hidden>
          <h2 tabindex="-1">{intent(t("Review your request","Vérifiez votre demande"),t("Review your application","Vérifiez votre candidature"))}</h2>
          <dl data-summary></dl>
          <p class="rq-help" data-disclosure>{policy if delivery else preview}</p>
          <div class="rq-warning" role="alert" data-error hidden><span data-error-text></span>
            <p class="rq-fallback" data-alternate hidden>{t("You can also email us at", "Vous pouvez aussi nous écrire à")} {contact}.</p>
          </div>
          <div class="rq-actions">
            <button class="btn rq-primary" type="button" data-send><span></span> {ARROW}</button>
            <button class="rq-link" data-edit type="button">{t("Edit details","Modifier les détails")}</button>
          </div>
        </section>
        <section class="rq-done" data-done hidden>
          <svg viewBox="0 0 50 50" width="58" height="58" fill="none" stroke="currentColor" stroke-width="3" aria-hidden="true"><circle cx="25" cy="25" r="22"/><path d="m14 26 7 7 15-16"/></svg>
          <h2 tabindex="-1"></h2>
          <p role="status"></p>
          <button class="btn rq-primary" type="button" data-again>{t("Start again","Recommencer")} {ARROW}</button>
        </section>
      </div>
      <aside class="rq-plan">
        <div class="rq-diagram">
          { (BASE / 'elevation.svg').read_text(encoding='utf-8') }
        </div>
        <div class="rq-plan-content">
          <h2>{intent(t("Your project","Votre projet"),t("Your application","Votre candidature"))}</h2>
          <p class="rq-scope" aria-live="polite" data-scope>{t("Your selections will appear here.","Vos choix s’afficheront ici.")}</p>
          <p>{intent(t("Site access, surface condition and local flight restrictions affect feasibility and cost. We’ll confirm the scope before scheduling.", "L’accès, l’état des surfaces et les restrictions de vol influencent la faisabilité et le coût. Nous confirmerons les travaux avant de fixer une date."),
                     t("A submission starts a conversation. It does not guarantee an assignment.", "La candidature amorce une discussion. Elle ne garantit aucun mandat."))}</p>
          <a href="{privacy}">{t("Privacy policy","Politique de confidentialité")}</a>
        </div>
      </aside>
    </div>
  </div>
</section>'''
