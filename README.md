# 🏠 Lovelace AI Generator

Integrazione HACS per Home Assistant che usa **Claude AI (Anthropic)** per generare dashboard Lovelace tramite linguaggio naturale.

![Preview](preview.png)

## ✨ Funzionalità

- 💬 **Chat integrata** nel pannello laterale di Home Assistant
- 🤖 **Generazione YAML** automatica basata sulle tue entity reali
- 👁️ **Anteprima** della struttura prima di applicare
- ✏️ **Editor YAML** modificabile inline
- 🚀 **Applica con un click** la dashboard generata
- 🔄 **Conversazione multi-turno** per raffinare la dashboard
- ⚡ **Prompt rapidi** per i casi d'uso più comuni

---

## 📦 Installazione via HACS

### 1. Aggiungi il repository a HACS

1. Apri **HACS** in Home Assistant
2. Vai su **Integrations** → menu `⋮` → **Custom repositories**
3. Aggiungi l'URL del repository: `https://github.com/tuousername/lovelace-ai`
4. Categoria: **Integration**
5. Clicca **Add**

### 2. Installa l'integrazione

1. In HACS → Integrations, cerca **"Lovelace AI Generator"**
2. Clicca **Download**
3. Riavvia Home Assistant

### 3. Installa il file frontend

Copia manualmente la cartella `www/lovelace-ai-panel/` nella cartella `www/` della tua installazione HA:

```
/config/www/lovelace-ai-panel/lovelace-ai-panel.js
```

### 4. Configura l'integrazione

1. Vai su **Impostazioni** → **Dispositivi e Servizi** → **Aggiungi integrazione**
2. Cerca **"Lovelace AI Generator"**
3. Inserisci la tua **API Key Anthropic**
   - Ottienila su: https://console.anthropic.com/account/keys
4. Scegli il modello (consigliato: `claude-sonnet-4-20250514`)
5. Clicca **Invia**

### 5. Registra il pannello (configuration.yaml)

Aggiungi al tuo `configuration.yaml`:

```yaml
panel_custom:
  - name: lovelace-ai-panel
    url_path: lovelace-ai
    sidebar_title: Lovelace AI
    sidebar_icon: mdi:creation
    module_url: /local/lovelace-ai-panel/lovelace-ai-panel.js
```

Riavvia HA per applicare.

---

## 🚀 Utilizzo

1. Clicca su **"Lovelace AI"** nella barra laterale
2. Descrivi la dashboard che vuoi in linguaggio naturale, es:
   - *"Crea una dashboard per il soggiorno con luci, temperatura e la TV"*
   - *"Fai una vista sicurezza con le telecamere e il sensore porta"*
   - *"Genera una dashboard energia con i consumi in tempo reale"*
3. L'AI usa le tue **entity reali** per generare il YAML
4. Modifica il YAML nell'editor se necessario
5. Clicca **🚀 Applica Dashboard**
6. Trova la dashboard in **Impostazioni → Dashboard**

---

## 💡 Esempi di prompt

| Prompt | Risultato |
|--------|-----------|
| "Dashboard casa completa con tutte le stanze" | Vista per ogni area con relative entity |
| "Pannello luci con slider luminosità" | Card light per ogni luce con controllo |
| "Vista climatizzazione con grafici temperatura" | Termostati + history-graph sensori |
| "Dashboard sicurezza con allarme e porte" | Binary sensor, camera, allarme |
| "Monitor energia in tempo reale" | Gauge, sensor e grafici consumi |

---

## 🔧 Servizi HA disponibili

```yaml
# Genera una dashboard via servizio
service: lovelace_ai.generate_dashboard
data:
  prompt: "Dashboard per il bagno con temperatura e umidità"

# Applica un YAML esistente
service: lovelace_ai.apply_dashboard
data:
  yaml: |
    title: Bagno
    views:
      - title: Bagno
        cards:
          - type: sensor
            entity: sensor.temperatura_bagno
```

---

## ⚙️ Requisiti

- Home Assistant 2023.1+
- Account Anthropic con API key attiva
- HACS installato

## 📝 Note

- Il pannello usa le entity in tempo reale dalla tua istanza HA
- La conversazione è contestuale: puoi raffinare la dashboard con messaggi successivi
- Il YAML generato è sempre modificabile prima di applicarlo
- Le dashboard vengono salvate nello storage HA (non sovrascrivono quelle esistenti)

## 📄 Licenza

MIT License
