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

        stage('Deploy to Application EC2') {
            steps {
                sshagent(credentials: ['app-server-ssh']) {
                    sh '''
                        ssh -o StrictHostKeyChecking=no ubuntu@172.31.28.136 '
                            cd /home/ubuntu/student-management-portal &&
                            git pull origin main &&
                            docker build -t student-management:v1 . &&
                            docker rm -f student-portal || true
                        '

                        ssh -o StrictHostKeyChecking=no ubuntu@172.31.28.136 '
                            docker run -d --name student-portal -p 80:5000 student-management:v1
                        '
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker rm -f student-test || true'
        }
    }
}
