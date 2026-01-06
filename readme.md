🎵 Music Wallpaper Sync

Music Wallpaper Sync est une application Windows discrète (System Tray) qui transforme votre fond d'écran en temps réel selon la musique que vous écoutez. Elle récupère la pochette de l'album via les contrôles média de Windows et génère un fond d'écran stylisé avec un effet de flou artistique.

✨ Fonctionnalités

Détection Automatique : Fonctionne avec Spotify, YouTube (Chrome/Edge), VLC, iTunes, Deezer et bien d'autres.

Effet Visuel "Premium" : Crée un arrière-plan flou et assombri basé sur les couleurs de la pochette, avec l'image originale nette au centre.

Intégration Tray : Une icône élégante dans la barre des tâches pour gérer l'application.

Mise à jour Intelligente : Ne change le fond d'écran que lorsqu'un nouveau morceau est détecté pour économiser les ressources.

DA Moderne : Icône et interface conçues avec un dégradé violet/bleu électrique.

📋 Prérequis

Système : Windows 10 ou Windows 11.

Langage : Python 3.10 ou plus récent.

🚀 Installation

Cloner ou télécharger les fichiers du projet dans un dossier.

Installer les dépendances nécessaires via votre terminal :

pip install winsdk pystray Pillow


🛠️ Structure du Projet

Le projet est divisé en modules atomiques pour une maintenance facilitée :

main.py : Point d'entrée, gère la boucle principale et l'icône de la barre des tâches.

media_manager.py : Communique avec les API Windows pour extraire les métadonnées de la musique.

image_processor.py : Gère la création graphique du fond d'écran (filtres, flou, composition).

system_utils.py : Contient les fonctions système (changement du wallpaper, génération de l'icône).

🎮 Utilisation

Lancez simplement le script principal :

python main.py


L'icône apparaîtra dans votre zone de notification (près de l'horloge). Dès que vous lancez une musique, votre fond d'écran se synchronisera automatiquement après quelques secondes.

Note : Cette application utilise l'API winsdk pour accéder aux informations de lecture globale de Windows.