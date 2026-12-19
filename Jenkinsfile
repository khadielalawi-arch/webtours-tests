// Pipeline Jenkins pour les tests Selenium de WebTours (agent Windows).
// Prerequis sur la machine du build : Python 3.10+, Chrome, WebTours installe
// (dossier WT_HOME), plugins Git + Pipeline + JUnit.
pipeline {
    agent any

    options {
        timeout(time: 45, unit: 'MINUTES')   // la suite complete dure environ 20 minutes
        disableConcurrentBuilds()            // un seul build a la fois : WebTours utilise le port 1080
    }

    // triggers { pollSCM('H/5 * * * *') }   // a decommenter : un build a chaque nouveau commit

    environment {
        WT_HOME          = 'C:\\WebTours'    // dossier qui contient StartServer.bat : a adapter
        WT_HEADLESS      = '1'               // Chrome sans fenetre (Jenkins n'a pas d'ecran)
        PYTHONUTF8       = '1'
        PYTHONIOENCODING = 'utf-8'
        PYTHONUNBUFFERED = '1'                   // sortie de pytest affichee en direct dans la console
        PYTEST_ADDOPTS   = '-v --durations=10'   // une ligne par test + les 10 tests les plus lents
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Verification') {
            steps {
                bat 'python --version'
                bat 'if not exist "%WT_HOME%\\StartServer.bat" (echo ERREUR: StartServer.bat introuvable dans %WT_HOME% & exit /b 1)'
            }
        }

        stage('Tests automatiques') {
            steps {
                // run_tests.bat : prepare Python, demarre WebTours, lance pytest + Selenium.
                // Un test en echec = un bug detecte : le build devient UNSTABLE (jaune), pas rouge.
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    bat 'call run_tests.bat'
                }
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/results.xml'
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
        }
    }
}