pipeline {
    agent any

    tools { nodejs 'node20' }   // Configure a NodeJS installation named "node20" in Manage Jenkins > Tools

    environment {
        IMAGE_NAME  = 'lab7-cicd-app'
        REGISTRY    = 'docker.io/omkaartehckie'          // change me
        REGISTRY_CREDS = 'dockerhub-omkaartehckie'    // Jenkins username/password credential ID
    }

    options {
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Test') {
            steps { sh 'npm test' }
        }

        stage('Build') {
            steps {
                sh 'npm run build'
                archiveArtifacts artifacts: 'dist/**', fingerprint: true
            }
        }

        stage('Docker Build & Push') {
            when { branch 'main' }
            steps {
                script {
                    def tag = "${REGISTRY}/${IMAGE_NAME}:${env.BUILD_NUMBER}"
                    docker.withRegistry('https://index.docker.io/v1/', REGISTRY_CREDS) {
                        def img = docker.build(tag)
                        img.push()
                        img.push('latest')
                    }
                }
            }
        }

        stage('Deploy to Staging') {
            when { branch 'main' }
            steps {
                sh '''
                    docker rm -f ${IMAGE_NAME}-staging || true
                    docker run -d --name ${IMAGE_NAME}-staging -p 3001:3000 ${REGISTRY}/${IMAGE_NAME}:${BUILD_NUMBER}
                    sleep 3
                    curl -f http://localhost:3001/health
                '''
            }
        }

        stage('Approve Production') {
            when { branch 'main' }
            steps { input message: 'Deploy to production?', ok: 'Deploy' }
        }

        stage('Deploy to Production') {
            when { branch 'main' }
            steps {
                sh '''
                    docker rm -f ${IMAGE_NAME}-prod || true
                    docker run -d --name ${IMAGE_NAME}-prod -p 3000:3000 ${REGISTRY}/${IMAGE_NAME}:${BUILD_NUMBER}
                '''
            }
        }
    }

    post {
        success { echo 'Pipeline succeeded' }
        failure { echo 'Pipeline failed' }
        always  { cleanWs() }
    }
}

