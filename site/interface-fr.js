(() => {
'use strict';
const ui = {
  "dropdown": "<div class=\"absolute top-full left-0 mt-2 w-56 glass rounded-xl p-2 shadow-2xl\"><a href=\"/fr/services/nettoyage-vitres\" class=\"flex items-center gap-3 px-4 py-2.5 text-sm text-slate hover:text-white hover:bg-sky-electric/10 rounded-lg transition-all\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4 text-sky-electric\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M9 4.5a.75.75 0 0 1 .721.544l.813 2.846a3.75 3.75 0 0 0 2.576 2.576l2.846.813a.75.75 0 0 1 0 1.442l-2.846.813a3.75 3.75 0 0 0-2.576 2.576l-.813 2.846a.75.75 0 0 1-1.442 0l-.813-2.846a3.75 3.75 0 0 0-2.576-2.576l-2.846-.813a.75.75 0 0 1 0-1.442l2.846-.813A3.75 3.75 0 0 0 7.466 7.89l.813-2.846A.75.75 0 0 1 9 4.5ZM18 1.5a.75.75 0 0 1 .728.568l.258 1.036c.236.94.97 1.674 1.91 1.91l1.036.258a.75.75 0 0 1 0 1.456l-1.036.258c-.94.236-1.674.97-1.91 1.91l-.258 1.036a.75.75 0 0 1-1.456 0l-.258-1.036a2.625 2.625 0 0 0-1.91-1.91l-1.036-.258a.75.75 0 0 1 0-1.456l1.036-.258a2.625 2.625 0 0 0 1.91-1.91l.258-1.036A.75.75 0 0 1 18 1.5ZM16.5 15a.75.75 0 0 1 .712.513l.394 1.183c.15.447.5.799.948.948l1.183.395a.75.75 0 0 1 0 1.422l-1.183.395c-.447.15-.799.5-.948.948l-.395 1.183a.75.75 0 0 1-1.422 0l-.395-1.183a1.5 1.5 0 0 0-.948-.948l-1.183-.395a.75.75 0 0 1 0-1.422l1.183-.395c.447-.15.799-.5.948-.948l.395-1.183A.75.75 0 0 1 16.5 15Z\" clip-rule=\"evenodd\"></path></svg>Nettoyage de vitres</a><a href=\"/fr/services/nettoyage-panneaux-solaires\" class=\"flex items-center gap-3 px-4 py-2.5 text-sm text-slate hover:text-white hover:bg-sky-electric/10 rounded-lg transition-all\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4 text-sky-electric\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M14.615 1.595a.75.75 0 0 1 .359.852L12.982 9.75h7.268a.75.75 0 0 1 .548 1.262l-10.5 11.25a.75.75 0 0 1-1.272-.71l1.992-7.302H3.75a.75.75 0 0 1-.548-1.262l10.5-11.25a.75.75 0 0 1 .913-.143Z\" clip-rule=\"evenodd\"></path></svg>Panneaux solaires</a><a href=\"/fr/services/facade-immeuble\" class=\"flex items-center gap-3 px-4 py-2.5 text-sm text-slate hover:text-white hover:bg-sky-electric/10 rounded-lg transition-all\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4 text-sky-electric\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M3 2.25a.75.75 0 0 0 0 1.5v16.5h-.75a.75.75 0 0 0 0 1.5H15v-18a.75.75 0 0 0 0-1.5H3ZM6.75 19.5v-2.25a.75.75 0 0 1 .75-.75h3a.75.75 0 0 1 .75.75v2.25a.75.75 0 0 1-.75.75h-3a.75.75 0 0 1-.75-.75ZM6 6.75A.75.75 0 0 1 6.75 6h.75a.75.75 0 0 1 0 1.5h-.75A.75.75 0 0 1 6 6.75ZM6.75 9a.75.75 0 0 0 0 1.5h.75a.75.75 0 0 0 0-1.5h-.75ZM6 12.75a.75.75 0 0 1 .75-.75h.75a.75.75 0 0 1 0 1.5h-.75a.75.75 0 0 1-.75-.75ZM10.5 6a.75.75 0 0 0 0 1.5h.75a.75.75 0 0 0 0-1.5h-.75Zm-.75 3.75A.75.75 0 0 1 10.5 9h.75a.75.75 0 0 1 0 1.5h-.75a.75.75 0 0 1-.75-.75ZM10.5 12a.75.75 0 0 0 0 1.5h.75a.75.75 0 0 0 0-1.5h-.75ZM16.5 6.75v15h5.25a.75.75 0 0 0 0-1.5H21v-12a.75.75 0 0 0 0-1.5h-4.5Zm1.5 4.5a.75.75 0 0 1 .75-.75h.008a.75.75 0 0 1 .75.75v.008a.75.75 0 0 1-.75.75h-.008a.75.75 0 0 1-.75-.75v-.008Zm.75 2.25a.75.75 0 0 0-.75.75v.008c0 .414.336.75.75.75h.008a.75.75 0 0 0 .75-.75v-.008a.75.75 0 0 0-.75-.75h-.008ZM18 17.25a.75.75 0 0 1 .75-.75h.008a.75.75 0 0 1 .75.75v.008a.75.75 0 0 1-.75.75h-.008a.75.75 0 0 1-.75-.75v-.008Z\" clip-rule=\"evenodd\"></path></svg>Façade d'immeuble</a><a href=\"/fr/services/lavage-pression\" class=\"flex items-center gap-3 px-4 py-2.5 text-sm text-slate hover:text-white hover:bg-sky-electric/10 rounded-lg transition-all\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4 text-sky-electric\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M10.5 3.798v5.02a3 3 0 0 1-.879 2.121l-2.377 2.377a9.845 9.845 0 0 1 5.091 1.013 8.315 8.315 0 0 0 5.713.636l.285-.071-3.954-3.955a3 3 0 0 1-.879-2.121v-5.02a23.614 23.614 0 0 0-3 0Zm4.5.138a.75.75 0 0 0 .093-1.495A24.837 24.837 0 0 0 12 2.25a25.048 25.048 0 0 0-3.093.191A.75.75 0 0 0 9 3.936v4.882a1.5 1.5 0 0 1-.44 1.06l-6.293 6.294c-1.62 1.621-.903 4.475 1.471 4.88 2.686.46 5.447.698 8.262.698 2.816 0 5.576-.239 8.262-.697 2.373-.406 3.092-3.26 1.47-4.881L15.44 9.879A1.5 1.5 0 0 1 15 8.818V3.936Z\" clip-rule=\"evenodd\"></path></svg>Lavage à pression</a><a href=\"/fr/services/nettoyage-toiture\" class=\"flex items-center gap-3 px-4 py-2.5 text-sm text-slate hover:text-white hover:bg-sky-electric/10 rounded-lg transition-all\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4 text-sky-electric\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M12.516 2.17a.75.75 0 0 0-1.032 0 11.209 11.209 0 0 1-7.877 3.08.75.75 0 0 0-.722.515A12.74 12.74 0 0 0 2.25 9.75c0 5.942 4.064 10.933 9.563 12.348a.749.749 0 0 0 .374 0c5.499-1.415 9.563-6.406 9.563-12.348 0-1.39-.223-2.73-.635-3.985a.75.75 0 0 0-.722-.516l-.143.001c-2.996 0-5.717-1.17-7.734-3.08Zm3.094 8.016a.75.75 0 1 0-1.22-.872l-3.236 4.53L9.53 12.22a.75.75 0 0 0-1.06 1.06l2.25 2.25a.75.75 0 0 0 1.14-.094l3.75-5.25Z\" clip-rule=\"evenodd\"></path></svg>Nettoyage de toiture</a><a href=\"/fr/services/nettoyage-gouttieres\" class=\"flex items-center gap-3 px-4 py-2.5 text-sm text-slate hover:text-white hover:bg-sky-electric/10 rounded-lg transition-all\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4 text-sky-electric\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M12 6.75a5.25 5.25 0 0 1 6.775-5.025.75.75 0 0 1 .313 1.248l-3.32 3.319c.063.475.276.934.641 1.299.365.365.824.578 1.3.64l3.318-3.319a.75.75 0 0 1 1.248.313 5.25 5.25 0 0 1-5.472 6.756c-1.018-.086-1.87.1-2.309.634L7.344 21.3A3.298 3.298 0 1 1 2.7 16.657l8.684-7.151c.533-.44.72-1.291.634-2.309A5.342 5.342 0 0 1 12 6.75ZM4.117 19.125a.75.75 0 0 1 .75-.75h.008a.75.75 0 0 1 .75.75v.008a.75.75 0 0 1-.75.75h-.008a.75.75 0 0 1-.75-.75v-.008Z\" clip-rule=\"evenodd\"></path><path d=\"m10.076 8.64-2.201-2.2V4.874a.75.75 0 0 0-.364-.643l-3.75-2.25a.75.75 0 0 0-.916.113l-.75.75a.75.75 0 0 0-.113.916l2.25 3.75a.75.75 0 0 0 .643.364h1.564l2.062 2.062 1.575-1.297Z\"></path><path fill-rule=\"evenodd\" d=\"m12.556 17.329 4.183 4.182a3.375 3.375 0 0 0 4.773-4.773l-3.306-3.305a6.803 6.803 0 0 1-1.53.043c-.394-.034-.682-.006-.867.042a.589.589 0 0 0-.167.063l-3.086 3.748Zm3.414-1.36a.75.75 0 0 1 1.06 0l1.875 1.876a.75.75 0 1 1-1.06 1.06L15.97 17.03a.75.75 0 0 1 0-1.06Z\" clip-rule=\"evenodd\"></path></svg>Gouttières</a></div>",
  "drawer": "<div class=\"fixed inset-0 xl:hidden\" style=\"z-index: 99999;\"><div class=\"absolute inset-0 bg-black/60\"></div><div class=\"absolute right-0 top-0 bottom-0 w-80 bg-carbon-dark/95 backdrop-blur-xl shadow-2xl overflow-y-auto\" style=\"z-index: 100000;\"><div class=\"p-6\"><button class=\"absolute top-4 right-4 p-2 text-white\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-6 h-6\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M5.47 5.47a.75.75 0 0 1 1.06 0L12 10.94l5.47-5.47a.75.75 0 1 1 1.06 1.06L13.06 12l5.47 5.47a.75.75 0 1 1-1.06 1.06L12 13.06l-5.47 5.47a.75.75 0 0 1-1.06-1.06L10.94 12 5.47 6.53a.75.75 0 0 1 0-1.06Z\" clip-rule=\"evenodd\"></path></svg></button><div class=\"mt-12 space-y-1\"><div><a href=\"/fr/services\" class=\"block px-4 py-3 text-white hover:text-sky-electric font-medium rounded-lg hover:bg-sky-electric/5 transition-all\">Services</a><a href=\"/fr/services/nettoyage-vitres\" class=\"flex items-center gap-2 px-8 py-2 text-sm text-slate hover:text-sky-electric transition\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M9 4.5a.75.75 0 0 1 .721.544l.813 2.846a3.75 3.75 0 0 0 2.576 2.576l2.846.813a.75.75 0 0 1 0 1.442l-2.846.813a3.75 3.75 0 0 0-2.576 2.576l-.813 2.846a.75.75 0 0 1-1.442 0l-.813-2.846a3.75 3.75 0 0 0-2.576-2.576l-2.846-.813a.75.75 0 0 1 0-1.442l2.846-.813A3.75 3.75 0 0 0 7.466 7.89l.813-2.846A.75.75 0 0 1 9 4.5ZM18 1.5a.75.75 0 0 1 .728.568l.258 1.036c.236.94.97 1.674 1.91 1.91l1.036.258a.75.75 0 0 1 0 1.456l-1.036.258c-.94.236-1.674.97-1.91 1.91l-.258 1.036a.75.75 0 0 1-1.456 0l-.258-1.036a2.625 2.625 0 0 0-1.91-1.91l-1.036-.258a.75.75 0 0 1 0-1.456l1.036-.258a2.625 2.625 0 0 0 1.91-1.91l.258-1.036A.75.75 0 0 1 18 1.5ZM16.5 15a.75.75 0 0 1 .712.513l.394 1.183c.15.447.5.799.948.948l1.183.395a.75.75 0 0 1 0 1.422l-1.183.395c-.447.15-.799.5-.948.948l-.395 1.183a.75.75 0 0 1-1.422 0l-.395-1.183a1.5 1.5 0 0 0-.948-.948l-1.183-.395a.75.75 0 0 1 0-1.422l1.183-.395c.447-.15.799-.5.948-.948l.395-1.183A.75.75 0 0 1 16.5 15Z\" clip-rule=\"evenodd\"></path></svg>Nettoyage de vitres</a><a href=\"/fr/services/nettoyage-panneaux-solaires\" class=\"flex items-center gap-2 px-8 py-2 text-sm text-slate hover:text-sky-electric transition\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M14.615 1.595a.75.75 0 0 1 .359.852L12.982 9.75h7.268a.75.75 0 0 1 .548 1.262l-10.5 11.25a.75.75 0 0 1-1.272-.71l1.992-7.302H3.75a.75.75 0 0 1-.548-1.262l10.5-11.25a.75.75 0 0 1 .913-.143Z\" clip-rule=\"evenodd\"></path></svg>Panneaux solaires</a><a href=\"/fr/services/facade-immeuble\" class=\"flex items-center gap-2 px-8 py-2 text-sm text-slate hover:text-sky-electric transition\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M3 2.25a.75.75 0 0 0 0 1.5v16.5h-.75a.75.75 0 0 0 0 1.5H15v-18a.75.75 0 0 0 0-1.5H3ZM6.75 19.5v-2.25a.75.75 0 0 1 .75-.75h3a.75.75 0 0 1 .75.75v2.25a.75.75 0 0 1-.75.75h-3a.75.75 0 0 1-.75-.75ZM6 6.75A.75.75 0 0 1 6.75 6h.75a.75.75 0 0 1 0 1.5h-.75A.75.75 0 0 1 6 6.75ZM6.75 9a.75.75 0 0 0 0 1.5h.75a.75.75 0 0 0 0-1.5h-.75ZM6 12.75a.75.75 0 0 1 .75-.75h.75a.75.75 0 0 1 0 1.5h-.75a.75.75 0 0 1-.75-.75ZM10.5 6a.75.75 0 0 0 0 1.5h.75a.75.75 0 0 0 0-1.5h-.75Zm-.75 3.75A.75.75 0 0 1 10.5 9h.75a.75.75 0 0 1 0 1.5h-.75a.75.75 0 0 1-.75-.75ZM10.5 12a.75.75 0 0 0 0 1.5h.75a.75.75 0 0 0 0-1.5h-.75ZM16.5 6.75v15h5.25a.75.75 0 0 0 0-1.5H21v-12a.75.75 0 0 0 0-1.5h-4.5Zm1.5 4.5a.75.75 0 0 1 .75-.75h.008a.75.75 0 0 1 .75.75v.008a.75.75 0 0 1-.75.75h-.008a.75.75 0 0 1-.75-.75v-.008Zm.75 2.25a.75.75 0 0 0-.75.75v.008c0 .414.336.75.75.75h.008a.75.75 0 0 0 .75-.75v-.008a.75.75 0 0 0-.75-.75h-.008ZM18 17.25a.75.75 0 0 1 .75-.75h.008a.75.75 0 0 1 .75.75v.008a.75.75 0 0 1-.75.75h-.008a.75.75 0 0 1-.75-.75v-.008Z\" clip-rule=\"evenodd\"></path></svg>Façade d'immeuble</a><a href=\"/fr/services/lavage-pression\" class=\"flex items-center gap-2 px-8 py-2 text-sm text-slate hover:text-sky-electric transition\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M10.5 3.798v5.02a3 3 0 0 1-.879 2.121l-2.377 2.377a9.845 9.845 0 0 1 5.091 1.013 8.315 8.315 0 0 0 5.713.636l.285-.071-3.954-3.955a3 3 0 0 1-.879-2.121v-5.02a23.614 23.614 0 0 0-3 0Zm4.5.138a.75.75 0 0 0 .093-1.495A24.837 24.837 0 0 0 12 2.25a25.048 25.048 0 0 0-3.093.191A.75.75 0 0 0 9 3.936v4.882a1.5 1.5 0 0 1-.44 1.06l-6.293 6.294c-1.62 1.621-.903 4.475 1.471 4.88 2.686.46 5.447.698 8.262.698 2.816 0 5.576-.239 8.262-.697 2.373-.406 3.092-3.26 1.47-4.881L15.44 9.879A1.5 1.5 0 0 1 15 8.818V3.936Z\" clip-rule=\"evenodd\"></path></svg>Lavage à pression</a><a href=\"/fr/services/nettoyage-toiture\" class=\"flex items-center gap-2 px-8 py-2 text-sm text-slate hover:text-sky-electric transition\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M12.516 2.17a.75.75 0 0 0-1.032 0 11.209 11.209 0 0 1-7.877 3.08.75.75 0 0 0-.722.515A12.74 12.74 0 0 0 2.25 9.75c0 5.942 4.064 10.933 9.563 12.348a.749.749 0 0 0 .374 0c5.499-1.415 9.563-6.406 9.563-12.348 0-1.39-.223-2.73-.635-3.985a.75.75 0 0 0-.722-.516l-.143.001c-2.996 0-5.717-1.17-7.734-3.08Zm3.094 8.016a.75.75 0 1 0-1.22-.872l-3.236 4.53L9.53 12.22a.75.75 0 0 0-1.06 1.06l2.25 2.25a.75.75 0 0 0 1.14-.094l3.75-5.25Z\" clip-rule=\"evenodd\"></path></svg>Nettoyage de toiture</a><a href=\"/fr/services/nettoyage-gouttieres\" class=\"flex items-center gap-2 px-8 py-2 text-sm text-slate hover:text-sky-electric transition\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M12 6.75a5.25 5.25 0 0 1 6.775-5.025.75.75 0 0 1 .313 1.248l-3.32 3.319c.063.475.276.934.641 1.299.365.365.824.578 1.3.64l3.318-3.319a.75.75 0 0 1 1.248.313 5.25 5.25 0 0 1-5.472 6.756c-1.018-.086-1.87.1-2.309.634L7.344 21.3A3.298 3.298 0 1 1 2.7 16.657l8.684-7.151c.533-.44.72-1.291.634-2.309A5.342 5.342 0 0 1 12 6.75ZM4.117 19.125a.75.75 0 0 1 .75-.75h.008a.75.75 0 0 1 .75.75v.008a.75.75 0 0 1-.75.75h-.008a.75.75 0 0 1-.75-.75v-.008Z\" clip-rule=\"evenodd\"></path><path d=\"m10.076 8.64-2.201-2.2V4.874a.75.75 0 0 0-.364-.643l-3.75-2.25a.75.75 0 0 0-.916.113l-.75.75a.75.75 0 0 0-.113.916l2.25 3.75a.75.75 0 0 0 .643.364h1.564l2.062 2.062 1.575-1.297Z\"></path><path fill-rule=\"evenodd\" d=\"m12.556 17.329 4.183 4.182a3.375 3.375 0 0 0 4.773-4.773l-3.306-3.305a6.803 6.803 0 0 1-1.53.043c-.394-.034-.682-.006-.867.042a.589.589 0 0 0-.167.063l-3.086 3.748Zm3.414-1.36a.75.75 0 0 1 1.06 0l1.875 1.876a.75.75 0 1 1-1.06 1.06L15.97 17.03a.75.75 0 0 1 0-1.06Z\" clip-rule=\"evenodd\"></path></svg>Gouttières</a></div><div><a href=\"/fr/technologie\" class=\"block px-4 py-3 text-white hover:text-sky-electric font-medium rounded-lg hover:bg-sky-electric/5 transition-all\">Technologie</a></div><div><a href=\"/fr/comparaison-couts\" class=\"block px-4 py-3 text-white hover:text-sky-electric font-medium rounded-lg hover:bg-sky-electric/5 transition-all\">Économies</a></div><div><a href=\"/fr/industries\" class=\"block px-4 py-3 text-white hover:text-sky-electric font-medium rounded-lg hover:bg-sky-electric/5 transition-all\">Industries</a></div><div><a href=\"/fr/villes\" class=\"block px-4 py-3 text-white hover:text-sky-electric font-medium rounded-lg hover:bg-sky-electric/5 transition-all\">Villes</a></div><div><a href=\"/fr/blogue\" class=\"block px-4 py-3 text-white hover:text-sky-electric font-medium rounded-lg hover:bg-sky-electric/5 transition-all\">Blogue</a></div><div><a href=\"/fr/pour-operateurs\" class=\"block px-4 py-3 text-white hover:text-sky-electric font-medium rounded-lg hover:bg-sky-electric/5 transition-all\">Pour opérateurs</a></div><div class=\"flex items-center gap-2 px-4 py-3\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-5 h-5 text-sky-electric\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M9 2.25a.75.75 0 0 1 .75.75v1.506a49.384 49.384 0 0 1 5.343.371.75.75 0 1 1-.186 1.489c-.66-.083-1.323-.151-1.99-.206a18.67 18.67 0 0 1-2.97 6.323c.318.384.65.753 1 1.107a.75.75 0 0 1-1.07 1.052A18.902 18.902 0 0 1 9 13.687a18.823 18.823 0 0 1-5.656 4.482.75.75 0 0 1-.688-1.333 17.323 17.323 0 0 0 5.396-4.353A18.72 18.72 0 0 1 5.89 8.598a.75.75 0 0 1 1.388-.568A17.21 17.21 0 0 0 9 11.224a17.168 17.168 0 0 0 2.391-5.165 48.04 48.04 0 0 0-8.298.307.75.75 0 0 1-.186-1.489 49.159 49.159 0 0 1 5.343-.371V3A.75.75 0 0 1 9 2.25ZM15.75 9a.75.75 0 0 1 .68.433l5.25 11.25a.75.75 0 1 1-1.36.634l-1.198-2.567h-6.744l-1.198 2.567a.75.75 0 0 1-1.36-.634l5.25-11.25A.75.75 0 0 1 15.75 9Zm-2.672 8.25h5.344l-2.672-5.726-2.672 5.726Z\" clip-rule=\"evenodd\"></path></svg><a href=\"/\" class=\"font-medium text-white hover:text-sky-electric\">EN</a><span class=\"text-slate/40\">|</span><a href=\"/fr\" class=\"font-medium text-sky-electric font-bold\">FR</a></div><a href=\"/fr/soumission\" class=\"flex items-center justify-center gap-2 text-center bg-sky-electric text-white font-semibold px-6 py-3 rounded-full mt-4\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-4 h-4\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M9.315 7.584C12.195 3.883 16.695 1.5 21.75 1.5a.75.75 0 0 1 .75.75c0 5.056-2.383 9.555-6.084 12.436A6.75 6.75 0 0 1 9.75 22.5a.75.75 0 0 1-.75-.75v-4.131A15.838 15.838 0 0 1 6.382 15H2.25a.75.75 0 0 1-.75-.75 6.75 6.75 0 0 1 7.815-6.666ZM15 6.75a2.25 2.25 0 1 0 0 4.5 2.25 2.25 0 0 0 0-4.5Z\" clip-rule=\"evenodd\"></path><path d=\"M5.26 17.242a.75.75 0 1 0-.897-1.203 5.243 5.243 0 0 0-2.05 5.022.75.75 0 0 0 .625.627 5.243 5.243 0 0 0 5.022-2.051.75.75 0 1 0-1.202-.897 3.744 3.744 0 0 1-3.008 1.51c0-1.23.592-2.323 1.51-3.008Z\"></path></svg>Soumission</a></div></div></div></div>",
  "close": "<svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-7 h-7\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path fill-rule=\"evenodd\" d=\"M5.47 5.47a.75.75 0 0 1 1.06 0L12 10.94l5.47-5.47a.75.75 0 1 1 1.06 1.06L13.06 12l5.47 5.47a.75.75 0 1 1-1.06 1.06L12 13.06l-5.47 5.47a.75.75 0 0 1-1.06-1.06L10.94 12 5.47 6.53a.75.75 0 0 1 0-1.06Z\" clip-rule=\"evenodd\"></path></svg>",
  "mobile-network": "<div class=\"jsx-aac9c3a7be018097 flex items-center justify-between gap-2 px-3 w-full\"><button aria-label=\"Previous\" class=\"jsx-aac9c3a7be018097 flex-shrink-0 w-10 h-10 flex items-center justify-center rounded-full border-2 border-white/30 text-white/70 hover:text-white hover:border-white/50 transition-all\"><svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.5\" class=\"jsx-aac9c3a7be018097\"><path d=\"M15 19l-7-7 7-7\" class=\"jsx-aac9c3a7be018097\"></path></svg></button><div class=\"jsx-aac9c3a7be018097 flex-1 min-w-0 flex justify-center\"><a href=\"https://snow-ca.vercel.app\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"jsx-aac9c3a7be018097 group flex items-center gap-2 hover:opacity-70 transition-opacity min-w-0\"><svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 448 512\" class=\"w-5 h-5 text-white/80 flex-shrink-0\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\"><path d=\"M440.3 345.2l-33.8-19.5 26-7c8.2-2.2 13.1-10.7 10.9-18.9l-4-14.9c-2.2-8.2-10.7-13.1-18.9-10.9l-70.8 19-63.9-37 63.8-36.9 70.8 19c8.2 2.2 16.7-2.7 18.9-10.9l4-14.9c2.2-8.2-2.7-16.7-10.9-18.9l-26-7 33.8-19.5c7.4-4.3 9.9-13.7 5.7-21.1L430.4 119c-4.3-7.4-13.7-9.9-21.1-5.7l-33.8 19.5 7-26c2.2-8.2-2.7-16.7-10.9-18.9l-14.9-4c-8.2-2.2-16.7 2.7-18.9 10.9l-19 70.8-62.8 36.2v-77.5l53.7-53.7c6.2-6.2 6.2-16.4 0-22.6l-11.3-11.3c-6.2-6.2-16.4-6.2-22.6 0L256 56.4V16c0-8.8-7.2-16-16-16h-32c-8.8 0-16 7.2-16 16v40.4l-19.7-19.7c-6.2-6.2-16.4-6.2-22.6 0L138.3 48c-6.3 6.2-6.3 16.4 0 22.6l53.7 53.7v77.5l-62.8-36.2-19-70.8c-2.2-8.2-10.7-13.1-18.9-10.9l-14.9 4c-8.2 2.2-13.1 10.7-10.9 18.9l7 26-33.8-19.5c-7.4-4.3-16.8-1.7-21.1 5.7L2.1 145.7c-4.3 7.4-1.7 16.8 5.7 21.1l33.8 19.5-26 7c-8.3 2.2-13.2 10.7-11 19l4 14.9c2.2 8.2 10.7 13.1 18.9 10.9l70.8-19 63.8 36.9-63.8 36.9-70.8-19c-8.2-2.2-16.7 2.7-18.9 10.9l-4 14.9c-2.2 8.2 2.7 16.7 10.9 18.9l26 7-33.8 19.6c-7.4 4.3-9.9 13.7-5.7 21.1l15.5 26.8c4.3 7.4 13.7 9.9 21.1 5.7l33.8-19.5-7 26c-2.2 8.2 2.7 16.7 10.9 18.9l14.9 4c8.2 2.2 16.7-2.7 18.9-10.9l19-70.8 62.8-36.2v77.5l-53.7 53.7c-6.3 6.2-6.3 16.4 0 22.6l11.3 11.3c6.2 6.2 16.4 6.2 22.6 0l19.7-19.7V496c0 8.8 7.2 16 16 16h32c8.8 0 16-7.2 16-16v-40.4l19.7 19.7c6.2 6.2 16.4 6.2 22.6 0l11.3-11.3c6.2-6.2 6.2-16.4 0-22.6L256 387.7v-77.5l62.8 36.2 19 70.8c2.2 8.2 10.7 13.1 18.9 10.9l14.9-4c8.2-2.2 13.1-10.7 10.9-18.9l-7-26 33.8 19.5c7.4 4.3 16.8 1.7 21.1-5.7l15.5-26.8c4.3-7.3 1.8-16.8-5.6-21z\"></path></svg><div class=\"jsx-aac9c3a7be018097 min-w-0\"><div class=\"jsx-aac9c3a7be018097 flex items-baseline gap-0\"><span class=\"jsx-aac9c3a7be018097 text-white font-bold text-base tracking-tight uppercase truncate\">Snow</span><span class=\"jsx-aac9c3a7be018097 text-white/40 font-bold text-base tracking-tight lowercase flex-shrink-0\">.ca</span></div><div class=\"jsx-aac9c3a7be018097 text-white/40 text-[9px] uppercase tracking-widest mt-0.5 truncate\">Snow Removal</div></div></a></div><button aria-label=\"Next\" class=\"jsx-aac9c3a7be018097 flex-shrink-0 w-10 h-10 flex items-center justify-center rounded-full border-2 border-white/30 text-white/70 hover:text-white hover:border-white/50 transition-all\"><svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.5\" class=\"jsx-aac9c3a7be018097\"><path d=\"M9 5l7 7-7 7\" class=\"jsx-aac9c3a7be018097\"></path></svg></button></div>",
  "success": "<section tabindex=\"-1\" class=\"min-h-[80vh] flex items-center justify-center bg-gradient-hero scroll-mt-24 outline-none\">\n<div class=\"max-w-lg mx-auto px-4 text-center\">\n<svg stroke=\"currentColor\" fill=\"currentColor\" stroke-width=\"0\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" class=\"w-16 h-16 text-eco mx-auto mb-6\" height=\"1em\" width=\"1em\" xmlns=\"http://www.w3.org/2000/svg\">\n<path fill-rule=\"evenodd\" d=\"M2.25 12c0-5.385 4.365-9.75 9.75-9.75s9.75 4.365 9.75 9.75-4.365 9.75-9.75 9.75S2.25 17.385 2.25 12Zm13.36-1.814a.75.75 0 1 0-1.22-.872l-3.236 4.53L9.53 12.22a.75.75 0 0 0-1.06 1.06l2.25 2.25a.75.75 0 0 0 1.14-.094l3.75-5.25Z\" clip-rule=\"evenodd\"></path></svg>\n<h1 class=\"text-4xl font-black mb-4\">Aperçu de la soumission</h1>\n<p role=\"status\" class=\"text-slate/70 text-lg mb-8\">Simulation locale uniquement. Rien n’a été envoyé ni enregistré.</p>\n<a href=\"/fr\" class=\"inline-flex items-center gap-2 bg-sky-electric text-white font-bold px-8 py-4 rounded-full\">Retour à l'accueil</a>\n</div>\n</section>",
  "prices": {
    "window-cleaning": "Fourchette typique · 200 $-500 $/étage",
    "solar-panel-cleaning": "Fourchette typique · 3 $-8 $/panneau",
    "building-facade": "Fourchette typique · 2 000 $-15 000 $",
    "pressure-washing": "Fourchette typique · 3 000 $-10 000 $",
    "roof-cleaning": "Fourchette typique · 300 $-800 $",
    "gutter-cleaning": "Fourchette typique · 150 $-400 $"
  }
};
// This file is wrapped by tools/build.py with "ui" from project/ui.
// No old framework, analytics, tracking, persistence, network API or remote calls.
const french = document.documentElement.lang === 'fr-CA';
const pick = (selector, root = document) => root.querySelector(selector);
const many = (selector, root = document) => Array.from(root.querySelectorAll(selector));
function fragment(source) {
  const t = document.createElement('template');
  t.innerHTML = source;
  return t.content.firstElementChild;
}

function navigation() {
  const header = pick('header');
  const services = pick('nav > div', header);
  const dropdown = fragment(ui.dropdown);
  const drawer = fragment(ui.drawer);
  const toggle = pick('button[aria-label="Menu"]', header);
  const icon = toggle.firstElementChild;
  const closeIcon = fragment(ui.close);
  function show() {
    if (!dropdown.isConnected) services.append(dropdown);
  }
  function hide() {
    // Removing a focused link can synchronously fire focusout.
    if (dropdown.contains(document.activeElement)) services.firstElementChild.focus();
    dropdown.remove();
  }
  services.addEventListener('mouseenter', show);
  services.addEventListener('mouseleave', hide);
  services.addEventListener('focusin', () => {
    if (!dropdown.isConnected) show();
  });
  services.addEventListener('focusout', e => {
    if (!services.contains(e.relatedTarget)) hide();
  });

  for (const a of many('a', drawer)) {
    if (['EN', 'FR'].includes(a.textContent)) {
      a.setAttribute('href', many('a', header).find(link => link.textContent === a.textContent).getAttribute('href'));
    }
  }
  function menu(open) {
    if (open) document.body.append(drawer);
    else drawer.remove();
    header.classList.toggle('z-50', !open);
    header.classList.toggle('z-[1]', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.replaceChildren(open ? closeIcon : icon);
  }
  toggle.addEventListener('click', () => menu(!drawer.isConnected));
  drawer.firstElementChild.addEventListener('click', () => menu(false));
  for (const link of many('button, a', drawer)) link.addEventListener('click', () => menu(false));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      menu(false);
      hide();
    }
  });
  matchMedia('(min-width: 1280px)').addEventListener('change', e => {
    if (e.matches && drawer.isConnected) menu(false);
  });
}

function network() {
  const prev = pick('button[aria-label="Scroll left"]');
  const next = pick('button[aria-label="Scroll right"]');
  const desktop = prev.parentElement;
  const container = desktop.parentElement;
  const strip = pick('.overflow-x-auto', desktop);
  const anchors = many('a', strip);
  // The desktop strip repeats the series three times to loop in each direction.
  const count = anchors.length / 3;
  function move(pixels) {
    strip.scrollBy({ left: pixels, behavior: 'smooth' });
  }
  prev.addEventListener('click', () => move(-300));
  next.addEventListener('click', () => move(300));
  strip.addEventListener('scroll', () => {
    const width = strip.scrollWidth / 3;
    if (strip.scrollLeft >= width * 2) strip.scrollLeft -= width;
    else if (strip.scrollLeft <= 0) strip.scrollLeft += width;
  });

  const mobile = fragment(ui['mobile-network']);
  const display = pick('a', mobile);
  let current = 0;
  function step(delta) {
    current = (current + delta + count) % count;
    const original = anchors[current];
    display.href = original.href;
    const svg = pick('svg', original).cloneNode(true);
    svg.setAttribute('class', pick('svg', display).getAttribute('class'));
    pick('svg', display).replaceWith(svg);
    for (const selector of ['span:first-child', 'span:last-child', 'a > div > div:last-child']) {
      pick(selector, display).textContent = pick(selector, original).textContent;
    }
  }
  pick('[aria-label="Previous"]', mobile).addEventListener('click', () => step(-1));
  pick('[aria-label="Next"]', mobile).addEventListener('click', () => step(1));
  const small = matchMedia('(max-width: 639px)');
  function adjust() {
    container.replaceChildren(small.matches ? mobile : desktop);
    if (small.matches) step(0);
    else strip.scrollLeft = strip.scrollWidth / 3;
  }
  adjust();
  small.addEventListener('change', adjust);
  document.fonts.ready.then(() => {
    if (!small.matches) strip.scrollLeft = strip.scrollWidth / 3;
  });
}

function selector() {
  const card = pick('[data-hero-quote-card]');
  if (!card) return;
  const buttons = many('button', card);
  const active = buttons[0].className;
  const inactive = buttons[1].className;
  const link = pick('a', card);
  const range = pick('[aria-live]', card);
  buttons.forEach((button, i) => button.addEventListener('click', () => {
    for (const b of buttons) {
      b.setAttribute('aria-pressed', String(b === button));
      b.className = b === button ? active : inactive;
    }
    const key = Object.keys(ui.prices)[i];
    link.setAttribute('href', link.pathname + '?service=' + key);
    range.textContent = ui.prices[key];
  }));
}

function calculator() {
  const sliders = many('input[type="range"]');
  if (!sliders.length) return;
  const [floors, area] = sliders;
  const cards = many('main .card-hover');
  const [money, time] = many('main .text-4xl.font-mono');
  const costs = [1, 0.65, 0.80, 0.38];
  const times = [1, 0.70, 0.85, 0.20];
  const dollars = n => french ? n.toLocaleString() + ' $' : '$' + n.toLocaleString();
  const day = french ? ' jour' : ' day';
  function update() {
    const cost = 2200 * floors.valueAsNumber + 0.3 * area.valueAsNumber;
    const days = Math.ceil(1.2 * floors.valueAsNumber);
    for (const input of sliders) {
      pick('label span', input.parentElement).textContent = input.valueAsNumber.toLocaleString();
    }
    cards.forEach((card, i) => {
      const duration = Math.max(1, Math.round(days * times[i]));
      pick('.font-mono.text-2xl', card).textContent = dollars(Math.round(cost * costs[i]));
      pick('.font-mono.text-lg', card).textContent = duration + day + (duration === 1 ? '' : 's');
    });
    money.textContent = dollars(Math.round(cost * 0.62));
    time.textContent = Math.round(days * 0.8) + day + 's';
  }
  for (const input of sliders) input.addEventListener('input', update);
  update();
}

function operators() {
  // The French page instead has direct links to each city.
  if (location.pathname.replace(/\/$/, '') !== '/operators') return;
  const buttons = many('main button');
  const active = buttons[0].className;
  const inactive = buttons[1].className;
  const grid = buttons[0].parentElement.nextElementSibling;
  const cards = Array.from(grid.children);
  const empty = document.createElement('p');
  empty.className = 'text-slate/60 text-center py-12';
  empty.textContent = 'No certified operators in this city yet — check back soon or apply to be the first.';
  buttons.forEach((b, index) => b.addEventListener('click', () => {
    for (const button of buttons) button.className = button === b ? active : inactive;
    const matches = cards.filter(c => index === 0 || pick('p', c).textContent.trim() === b.textContent);
    grid.replaceChildren(...matches);
    if (!matches.length) grid.replaceWith(empty);
    else if (empty.isConnected) empty.replaceWith(grid);
  }));
}

function normalizePhone(value) {
  const raw = value.trim().replace(/[^\d+]/g, '');
  const digits = raw.replace(/\D/g, '');
  if (raw.startsWith('+')) return digits.length >= 8 && digits.length <= 15 ? '+' + digits : null;
  if (digits.length === 10) return '+1' + digits;
  if (digits.length === 11 && digits.startsWith('1')) return '+' + digits;
  return null;
}

function quote() {
  const form = pick('main form');
  if (!form) return;
  const phone = form.elements.namedItem('phone');
  const service = new URLSearchParams(location.search).get('service');
  const index = [...Object.keys(ui.prices), 'multiple-services'].indexOf(service);
  if (index >= 0) many('input[name="service"]', form)[index].checked = true;
  const required = fragment('<p role="alert" class="text-center text-red-400 text-sm">Please fill in all required fields before submitting.</p>');
  const invalidPhone = fragment('<p role="alert" class="text-red-400 text-sm mt-2"></p>');
  invalidPhone.textContent = french ? 'Veuillez entrer un numéro de téléphone valide.' : 'Please enter a valid phone number.';
  form.addEventListener('input', event => {
    const field = event.target;
    if (field === phone) invalidPhone.remove();
    for (const f of many('[aria-invalid="true"]', form)) {
      if (f.name === field.name) f.setAttribute('aria-invalid', 'false');
    }
    if (!pick('[aria-invalid="true"]', form)) required.remove();
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    // EN has noValidate + custom required-field handling. FR uses native controls.
    if (!form.checkValidity()) {
      if (french) return form.reportValidity();
      const invalid = many(':invalid', form);
      for (const field of invalid) field.setAttribute('aria-invalid', 'true');
      pick('[type="submit"]', form).after(required);
      invalid[0].focus();
      return;
    }
    required.remove();
    if (phone.value.trim()) {
      const number = normalizePhone(phone.value);
      if (!number) {
        if (!french) phone.setAttribute('aria-invalid', 'true');
        phone.after(invalidPhone);
        return;
      }
      phone.value = number;
    }
    // Stop here. The original network submission and analytics are deliberately absent.
    const summary = fragment(ui.success);
    pick('main').replaceChildren(summary);
    summary.scrollIntoView({
      behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
      block: 'start'
    });
    summary.focus({ preventScroll: true });
  });
}

navigation();
network();
selector();
calculator();
operators();
quote();
})();
