package it.luxorshade.owtrend

import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage

/**
 * Riceve la push mandata dalla GitHub Action quando l'agent pubblica un report.
 * Funziona anche ad app chiusa: Android sveglia questo servizio all'arrivo del messaggio.
 */
class ReportMessagingService : FirebaseMessagingService() {

    override fun onMessageReceived(message: RemoteMessage) {
        val data = message.data
        val id = data["id"] ?: return
        val repo = Repository(applicationContext)
        if (!repo.notificationsEnabled) return
        // Se l'hai già visto (app aperta o notifica già arrivata), niente doppioni,
        // tranne per la prova lanciata a mano da GitHub
        if (id == repo.lastSeenId && data["test"] != "1") return

        ReportCheckWorker.showReportNotification(
            applicationContext,
            data["week"] ?: id,
            data["summary"] ?: "È disponibile il nuovo report settimanale."
        )
        repo.lastSeenId = id
    }

    override fun onNewToken(token: String) {
        // Con le notifiche per argomento il token non serve: basta rinnovare l'iscrizione
        ReportCheckWorker.subscribeToPush()
    }
}
