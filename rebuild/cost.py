from layout import translate, quote_link, loc
from shared import arrow
from quote import OPTIONS

def render(fr):
    t=translate(fr)
    def slider(name,title,unit,low,high,step,value):
        fmt=lambda n:format(n,',').replace(',',t(',',' '))
        return f'''<div class="adjust"><label for="{name}">{title} <span><output id="{name}-amount" for="{name}">{fmt(value)}</output> {unit}</span></label>
         <input type="range" id="{name}" min="{low}" max="{high}" step="{step}" value="{value}">
         <div><span>{fmt(low)}</span><span>{fmt(high)}</span></div></div>'''
    labels=t(['Drone','Rope access','Swing stage','Scaffolding'],['Drone','Accès sur corde','Nacelle suspendue','Échafaudage'])
    days=t('days','jours')
    amounts=t(['$22,420','$38,350','$47,200','$59,000'],['22 420 $','38 350 $','47 200 $','59 000 $'])
    bars=''.join(f'<li><div><b>{k}</b><strong>{amounts[i]}</strong></div><meter aria-hidden="true" value="{price}" min="0" max="100"></meter><small>{duration} {days}</small></li>' for i,(k,price,duration) in enumerate(zip(labels,[38,65,80,100],[5,17,20,24])))
    return f'''<div class="est"><div class="wrap">
    <div class="eyebrow">{t('Planning tool','Outil de planification')}</div>
    <h1>{t('Compare cleaning costs','Comparaison des coûts de nettoyage')}</h1>
    <p>{t('See how four access methods compare for the same building. Adjust the height and total area to wash. All prices are illustrative and in Canadian dollars.', 'Comparez quatre méthodes d’accès pour un même immeuble. Réglez la hauteur et la superficie totale à laver. Les prix sont indicatifs et en dollars canadiens.')}</p>
    <div class="calculator" data-service="{' '.join(OPTIONS['service'])}" data-city="{' '.join(OPTIONS['city'])}" data-property="{' '.join(OPTIONS['buildingType'])}">
    <div class="controls-box"><h2>{t('Your building','Votre immeuble')}</h2>
    {slider('floors',t('Storeys','Étages'),'',1,80,1,20)}
    {slider('area',t('Cleaning area','Surface à laver'),t('sq ft','pi²'),1000,200000,1000,50000)}
    <p>{t('Include only the surfaces you want washed. For one wall, multiply its width by its height in feet.','Comptez uniquement les surfaces à laver. Pour un mur, multipliez sa largeur par sa hauteur en pieds.')}</p>
    <button type="button" class="text-link" id="reset-example">{t('Reset example','Rétablir l’exemple')}</button></div>
    <div class="comparison"><h2>{t('Estimated cost and time','Coût et durée estimés')}</h2>
    <ul>{bars}</ul><div class="estimate-end"><span>{t('Difference vs. scaffolding','Écart avec l’échafaudage')}</span>
    <strong aria-live="polite">{t('$36,580 · 19 days','36 580 $ · 19 jours')}</strong></div></div></div>
    <div class="calc-end"><div><h2>{t('Request a site-specific price','Obtenez un prix pour votre immeuble')}</h2>
    <p>{t('Your measurements will carry over. An operator needs to check access, water supply and local conditions to confirm a price and schedule.', 'Vos dimensions seront reprises. Un pilote devra vérifier l’accès, l’alimentation en eau et les conditions locales pour confirmer le prix et la date.')}</p></div>
    <a class="btn" id="quote-estimate" href="{quote_link(fr)}?floors=20&amp;area=50000">{t('Get a quote','Demander une soumission')} {arrow}</a></div>
    <details><summary>{t('How the estimate is calculated','Méthode de calcul')}</summary>
    <p>{t('The example starts at $2,200 per storey plus $0.30 per square foot for scaffolding. It uses 65% of that cost for rope access, 80% for a swing stage and 38% for a drone. Time starts at 1.2 days per storey, rounded up. The other methods use 70%, 85% and 20% of that time, rounded to the nearest whole day with a one-day minimum.', 'Pour l’échafaudage, l’exemple prévoit 2 200 $ par étage et 0,30 $ par pied carré. Les coefficients sont de 65 % pour les cordes, 80 % pour la nacelle et 38 % pour le drone. La durée de base est de 1,2 jour par étage, arrondie au jour supérieur. Les autres méthodes prennent respectivement 70 %, 85 % et 20 % de cette durée, arrondie au jour près avec un minimum d’un jour.')}</p>
    <p>{t('These fixed assumptions illustrate a comparison. They exclude taxes, permits, special equipment, weather delays and site-specific charges. Some sites may require a combination of methods.', 'Ces hypothèses fixes servent à comparer les méthodes. Elles excluent les taxes, les permis, l’équipement spécialisé, les retards météo et les frais propres au site. Plusieurs méthodes peuvent être nécessaires.')}</p></details>
    </div></div>'''
