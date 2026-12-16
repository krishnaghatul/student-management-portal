pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t student-management:v1 .'
            }
        }

        stage('Test Application') {
            steps {
                sh '''
                    docker run -d --name student-test -p 8081:5000 student-management:v1
                    sleep 5
                    curl -f http://localhost:8081/health
                    docker stop student-test
                    docker rm student-test
                '''
            }
        }
    }

    post {
        always {
            sh 'docker rm -f student-test || true'
        }
    }
}
