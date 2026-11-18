pipeline {

    agent any

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        timestamps()
    }

    triggers {
        githubPush()
    }

    environment {
        STUDENT_ID = 'SP23-BAI-001'
        IMAGE = 'midterm-001'
        CONTAINER = 'midterm-api-001'
    }

    stages {

        stage('Checkout') {
            steps {
                deleteDir()
                checkout scm

                script {
                    env.GIT_COMMIT = sh(
                        script: 'git rev-parse HEAD',
                        returnStdout: true
                    ).trim()
                }
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    docker build --target deps \
                        -t midterm-deps:001 .
                '''
            }
        }

        stage('Retrain Model') {
            steps {
                sh '''
                    docker run --rm \
                        --user "$(id -u):$(id -g)" \
                        -e GIT_COMMIT="$GIT_COMMIT" \
                        -v "$PWD:/work" \
                        -w /work \
                        midterm-deps:001 \
                        python train.py

                    cat artifacts/metrics.json
                '''
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    docker run --rm \
                        --user "$(id -u):$(id -g)" \
                        -e GIT_COMMIT="$GIT_COMMIT" \
                        -v "$PWD:/work" \
                        -w /work \
                        midterm-deps:001 \
                        python -m unittest discover \
                        -s tests -v
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t "$IMAGE:latest" .'
            }
        }

        stage('Deploy to EC2') {
            steps {
                sh '''
                    docker rm -f "$CONTAINER" || true

                    docker run -d \
                        --name "$CONTAINER" \
                        --restart unless-stopped \
                        -p 8000:8000 \
                        "$IMAGE:latest"
                '''
            }
        }

        stage('Verify Deployment') {
            steps {
                sh '''
                    curl --fail --retry 15 \
                        --retry-connrefused \
                        --retry-delay 2 \
                        http://localhost:8000/metrics \
                        -o deployed_metrics.json

                    cat deployed_metrics.json

                    python3 -c "import json,os; m=json.load(open('deployed_metrics.json')); assert m['git_sha']==os.environ['GIT_COMMIT']; assert m==json.load(open('artifacts/metrics.json'))"
                '''
            }
        }
    }

    post {

        always {

            script {

                def metrics = fileExists('artifacts/metrics.json')
                    ? readFile('artifacts/metrics.json')
                    : 'Metrics unavailable'

                mail to: 'qasimalik@gmail.com',
                    subject: "SP23-BAI-001 - Build ${currentBuild.currentResult}",
                    body: """
Student: SP23-BAI-001
Status: ${currentBuild.currentResult}
Build Number: ${env.BUILD_NUMBER}

Metrics:
${metrics}

Deployment:
http://52.66.237.57:8000/metrics
"""
            }
        }
    }
}
