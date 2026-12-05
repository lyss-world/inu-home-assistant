# Inu for Home Assistant

Complete one Inu task by its full name or send a notification to your Inu inbox.
Tasks and notifications require an Inu account and a connection key.

## Set up

1. Add `https://github.com/lyss-world/inu-home-assistant` to HACS as an **Integration**.
2. Download **Inu** and restart Home Assistant.
3. In Inu Settings → Integrations → Home Assistant, create a connection key with the permissions you want.
4. In Home Assistant, choose **Settings → Devices & services → Add integration → Inu** select **Tasks and notifications** and paste the key.

## Turn on a PC

Update **Inu** to 1.0.7 in HACS and restart Home Assistant. If you already use Inu for tasks and notifications, keep that integration entry. Add a separate entry for each PC.

1. Copy the PC’s Ethernet MAC address from **Inu for Windows → Home Assistant → PC controls**.
2. In Home Assistant, add **Inu** again and select **Turn on PC (Wake-on-LAN)**. Enter a PC name and the MAC address.
3. Use **Turn on PC** on the new device or select the button in an automation.

Home Assistant broadcasts the packet on its local network. The PC must support
Wake-on-LAN in the intended power state. The MAC address is stored in Home
Assistant. The wake button works independently of the connection key and Windows
companion. If you need a specific local subnet, set its IPv4 broadcast address in the PC entry’s options. **Shut down PC** is available through the existing optional MQTT setup.

## Use

- **Inu device → Complete task:** Enter the full task name, such as `Wash to fluff`.
- **Inu device → Send notification:** Enter a message for the Inu inbox.
- **Automation → Inu → Complete task:** Fill in **Task name**. To reuse the result, set the response variable to `inu_result` and use `{{ inu_result.feedback }}`.
- **Last result** shows the latest outcome. Inu checks a missing confirmation automatically.

Existing connection keys and automation action IDs work with the HACS update.

## Data and access

Inu receives your text and a request ID over HTTPS. Exact completion and plain notifications need no model. Optional free-form commands may use the AI provider you configured in Inu. The integration reads connection status and action confirmations. A paired PC and its optional MQTT sensors work separately. Keep your key and HA backups private. To revoke the key, choose **Disconnect** in Inu.

[Setup help](https://inuwithyou.com/help/home-assistant.html)
