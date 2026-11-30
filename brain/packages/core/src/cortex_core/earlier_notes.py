"""Earlier wordings of the brain's reply notes, which replies an earlier build stored still hold."""

EARLIER_WORDINGS: tuple[str, ...] = (
    (
        "\n\n(The deep model stopped partway through, so this answer is unfinished. The text above "
        "is everything it produced.)"
    ),
    (
        "\n\n(This conversation and what the turn has read so far are longer than the deep model's "
        "context, so it stopped here. The text above is everything it produced. A new conversation "
        "gives the deep model its whole context.)"
    ),
    (
        "\n\n(Delegated work was still running when the handoff was due to start, so nothing was "
        "unloaded and the deep model did not take over. The answer above is what I have.)"
    ),
    (
        "\n\n(A reminder set in this turn first fires {when}, {day} {date} at {time}. Ask to "
        "change its first day if you meant a later one.)"
    ),
    (
        "\n\n(Rien n'a été supprimé de la mémoire avant le passage au modèle profond : aucun appel "
        "d'oubli n'a été exécuté.)"
    ),
    "\n\n(Still in memory, since your message names none of their words or asks to keep them:",
    "\n\n(Still in memory, since your message names none of their words:",
    (
        "\n\n(Noch gespeichert, weil Ihre Nachricht darum bittet, sie zu behalten, oder keines "
        "ihrer Wörter nennt:"
    ),
    (
        "\n\n(Todavía en memoria, porque tu mensaje pide guardarlos o no nombra ninguna de sus "
        "palabras:"
    ),
    (
        "\n\n(Toujours en mémoire, car votre message demande de les garder ou ne nomme aucun de "
        "leurs mots :"
    ),
    (
        "\n\n(Încă în memorie, pentru că mesajul tău cere să fie păstrate sau nu numește niciun "
        "cuvânt al lor:"
    ),
    (
        "\n\n(The reminder set in this turn repeats on that day of every month, not once a year. "
        "Ask to change it if you meant once a year.)"
    ),
    (
        "\n\n(The reminder set in this turn is for one day only. Ask to make it weekly if you "
        "meant every week.)"
    ),
    (
        "\n\n(This turn looked at your screen, and a picture cannot be handed to the deep model, "
        "so the handoff was not started. Nothing was unloaded. Ask again in a new message if you "
        "still want the deep model.)"
    ),
    (
        "\n\n(I stopped this answer because it started repeating the same line, so it is "
        "unfinished. Ask again, or ask in other words.)"
    ),
    (
        "\n\n(Ich habe diese Antwort beendet, weil sie anfing, dieselbe Zeile zu wiederholen, sie "
        "ist also unvollständig. Fragen Sie erneut, oder fragen Sie mit anderen Worten.)"
    ),
    (
        "\n\n(Detuve esta respuesta porque empezó a repetir la misma línea, así que está sin "
        "terminar. Pregunta de nuevo, o pregúntalo con otras palabras.)"
    ),
    (
        "\n\n(J'ai arrêté cette réponse parce qu'elle commençait à répéter la même ligne, elle est "
        "donc inachevée. Redemandez, ou demandez-le autrement.)"
    ),
    (
        "\n\n(Am oprit acest răspuns pentru că începuse să repete același rând, așa că este "
        "neterminat. Întreabă din nou sau întreabă în alte cuvinte.)"
    ),
    (
        "\n\n(The reminder set or changed in this turn is at {time}. Ask to change it if you meant "
        "another time of day.)"
    ),
    (
        "\n\n(Die hier erstellte oder geänderte Erinnerung ist auf {time} gestellt. Bitten Sie um "
        "eine Änderung, wenn Sie eine andere Uhrzeit meinten.)"
    ),
    (
        "\n\n(El recordatorio creado o cambiado aquí es a {las} {time}. Pide cambiarlo si te "
        "referías a otra hora del día.)"
    ),
    (
        "\n\n(El recordatorio creado o cambiado aquí es a las {time}. Pide cambiarlo si te "
        "referías a otra hora del día.)"
    ),
    (
        "\n\n(Le rappel créé ou modifié ici est fixé à {time}. Demandez à le modifier si vous "
        "pensiez à une autre heure.)"
    ),
    (
        "\n\n(Mementoul creat sau modificat aici este la ora {time}. Cere să fie schimbat dacă te "
        "gândeai la altă oră.)"
    ),
    (
        "\n\n(The handoff could not be recorded, so the deep model was not loaded and nothing was "
        "unloaded. The answer above is what I have.)"
    ),
    (
        "\n\n(The deep model could not be loaded, so the handoff was cancelled. The usual "
        "assistant is back and the answer above is what I have.)"
    ),
    "\n\n(Nothing was deleted from memory in this turn: it made no forget call.)",
    "\n\n(Hier wurde nichts aus dem Gedächtnis gelöscht: es gab keinen Aufruf zum Vergessen.)",
    "\n\n(Aquí no se borró nada de la memoria: no se hizo ninguna llamada de olvido.)",
    "\n\n(Rien n'a été supprimé de la mémoire ici : aucun appel d'oubli n'a été fait.)",
    "\n\n(Nu s-a șters nimic din memorie aici: nu s-a făcut niciun apel de uitare.)",
    (
        "\n\n(This machine has no deep model set up, so the handoff was not started and nothing "
        "was unloaded. The answer above is what I have.)"
    ),
    (
        "\n\n(Nothing was scheduled in this turn: no scheduling call in it succeeded. Ask again to "
        "schedule it.)"
    ),
    (
        "\n\n(Hier wurde nichts geplant: kein Aufruf zum Planen war erfolgreich. Bitten Sie erneut "
        "darum, um es zu planen.)"
    ),
    (
        "\n\n(Aquí no se programó nada: ninguna llamada de programación tuvo éxito. Pídelo de "
        "nuevo para programarlo.)"
    ),
    (
        "\n\n(Rien n'a été programmé ici : aucun appel de programmation n'a réussi. Redemandez-le "
        "pour le programmer.)"
    ),
    (
        "\n\n(Nu s-a programat nimic aici: niciun apel de programare nu a reușit. Cere din nou "
        "pentru a-l programa.)"
    ),
    (
        "\n\n(The reminder set in this turn is on {day} {date}. Ask to move it if you meant "
        "another day.)"
    ),
    (
        "\n\n(Die hier erstellte Erinnerung ist auf {day}, {date} gestellt. Bitten Sie um eine "
        "Verschiebung, wenn Sie einen anderen Tag meinten.)"
    ),
    (
        "\n\n(El recordatorio creado aquí es para el {day} {date}. Pide moverlo si te referías a "
        "otro día.)"
    ),
    (
        "\n\n(Le rappel créé ici est fixé au {day} {date}. Demandez à le déplacer si vous pensiez "
        "à un autre jour.)"
    ),
    (
        "\n\n(Mementoul creat aici este pentru {day}, {date}. Cere să fie mutat dacă te gândeai la "
        "altă zi.)"
    ),
)
