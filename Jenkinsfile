pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    stages {

        stage('Checkout') {
            when {
                expression {
                    params.REPO_URL?.trim() &&
                    params.GIT_BRANCH?.trim()
                }
            }
            steps {
                deleteDir()

                git url: params.REPO_URL.trim(),
                    branch: params.GIT_BRANCH.trim()

                script {
                    env.REVISION = sh(
                        script: 'git rev-parse HEAD',
                        returnStdout: true
                    ).trim()
                }

                echo "Branch=${params.GIT_BRANCH} SHA=${env.REVISION} BUILD=${env.BUILD_NUMBER}"
            }
        }

        stage('Validate') {
            steps {
                script {
                    if (!params.REPO_URL?.trim() ||
                        !params.GIT_BRANCH?.trim()) {
                        deleteDir()
                        error('REPO_URL and GIT_BRANCH must be set')
                    }

                    def port = params.APP_PORT ?: ''

                    if (!(port ==~ /[1-9][0-9]{3,4}/) ||
                        port.toInteger() < 1024 ||
                        port.toInteger() > 65535) {
                        error('Invalid APP_PORT')
                    }

                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error('DEPLOY requires RUN_TESTS=true')
                    }

                    def files = [
                        'requirements.txt',
                        'src/calculator.py',
                        'src/http_app.py',
                        'tests/test_calculator.py',
                        'tests/test_http_app.py',
                        'Dockerfile',
                        '.dockerignore',
                        'ansible/deploy.yml',
                        'Jenkinsfile',
                        'README.md'
                    ]

                    for (def file : files) {
                        if (!fileExists(file)) {
                            error("File missing: ${file}")
                        }
                    }
                }
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -r requirements.txt
                    .venv/bin/flake8 src tests
                '''
            }
        }

        stage('Test') {
            when {
                expression { params.RUN_TESTS }
            }
            steps {
                sh '''
                    .venv/bin/coverage run --source=src \
                        -m unittest discover -s tests -v
                '''
            }
            post {
                always {
                    sh '.venv/bin/coverage xml -o coverage.xml'
                }
            }
        }

        stage('Build Image') {
            steps {
                script {
                    env.APP_IMAGE = "student-app:${env.BUILD_NUMBER}-${env.REVISION.take(7)}"
                }

                sh 'docker build -t "$APP_IMAGE" .'
            }
        }

        stage('Deploy') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                sh '''
                    ansible-playbook --syntax-check ansible/deploy.yml

                    ansible-playbook ansible/deploy.yml \
                        -e "app_image=$APP_IMAGE app_port=$APP_PORT"
                '''
            }
        }

        stage('Verify') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                sh '''
                    curl --fail http://127.0.0.1:$APP_PORT/health \
                        -o health.json

                    python3 -c 'import json; assert json.load(open("health.json")) == {"status": "ok"}'

                    cat health.json
                '''
            }
        }
    }

    post {
        always {
            echo "Pipeline result: ${currentBuild.currentResult}"

            writeFile file: 'build-info.txt', text: """SHA=${env.REVISION ?: '-'}
BRANCH=${params.GIT_BRANCH}
BUILD_NUMBER=${env.BUILD_NUMBER}
IMAGE=${env.APP_IMAGE ?: '-'}
STATUS=${currentBuild.currentResult}
"""

            archiveArtifacts artifacts: 'build-info.txt,coverage.xml',
                             allowEmptyArchive: true
        }
    }
}
