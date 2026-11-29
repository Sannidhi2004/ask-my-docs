// Declarative pipeline mirroring .github/workflows/ci.yml: tests, then rebuild corpus + index and run the quality gate.
// Needs a Jenkins credential (Secret text) with id "sec-user-agent" holding "Your Name your@email" (SEC fair-access rule).
pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 45, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
        disableConcurrentBuilds()
    }

    environment {
        VENV = "${WORKSPACE}/.venv"
        HF_HOME = "${WORKSPACE}/.cache/huggingface"   // embedding model is cached between builds
    }

    stages {
        stage('Setup') {
            steps {
                sh '''
                    python3 -m venv "$VENV"
                    . "$VENV/bin/activate"
                    pip install --quiet --upgrade pip
                    pip install --quiet torch --index-url https://download.pytorch.org/whl/cpu
                    pip install --quiet -r requirements.txt
                '''
            }
        }

        stage('Unit tests') {
            steps {
                sh '. "$VENV/bin/activate" && python -m pytest -q --junitxml=pytest-report.xml'
            }
            post {
                always { junit allowEmptyResults: true, testResults: 'pytest-report.xml' }
            }
        }

        stage('Build corpus and index') {
            environment { SEC_USER_AGENT = credentials('sec-user-agent') }
            steps {
                sh '''
                    . "$VENV/bin/activate"
                    python scripts/download_data.py
                    python -m src.chunk
                    python -m src.index
                '''
            }
        }

        stage('Quality gate') {
            steps {
                sh '''
                    . "$VENV/bin/activate"
                    python eval/validate_golden.py
                    python eval/gate.py | tee gate-report.txt
                '''
            }
            post {
                always { archiveArtifacts artifacts: 'gate-report.txt', allowEmptyArchive: true }
            }
        }
    }

    post {
        success { echo 'Pipeline passed: tests green and retrieval quality above thresholds.' }
        failure { echo 'Pipeline failed: see the failing stage above.' }
    }
}
