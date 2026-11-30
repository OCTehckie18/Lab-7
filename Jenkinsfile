pipeline {
    agent any

    tools { nodejs 'node20' }   // NodeJS installation named "node20" in Manage Jenkins > Tools

    parameters {
        booleanParam(name: 'ENABLE_DOCKER', defaultValue: false,
                     description: 'Build and push the Docker image (needs Docker CLI on the agent)')
    }

    environment {
        IMAGE_NAME     = 'lab7-cicd-app'
        REGISTRY       = 'docker.io/omkaartehckie'
        REGISTRY_CREDS = 'dockerhub-credentials'   // Username/password credential ID (Docker Hub)
        DEPLOY_ROOT    = '/var/jenkins_home/deploy'
    }

    options {
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {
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
            when { allOf { branch 'main'; expression { params.ENABLE_DOCKER } } }
            steps {
                withCredentials([usernamePassword(credentialsId: REGISTRY_CREDS,
                                                  usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh '''
                        echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                        docker build -t ${REGISTRY}/${IMAGE_NAME}:${BUILD_NUMBER} -t ${REGISTRY}/${IMAGE_NAME}:latest .
                        docker push ${REGISTRY}/${IMAGE_NAME}:${BUILD_NUMBER}
                        docker push ${REGISTRY}/${IMAGE_NAME}:latest
                    '''
                }
            }
        }

        stage('Deploy to Staging') {
            when { branch 'main' }
            steps {
                sh '''
                    rm -rf ${DEPLOY_ROOT}/staging && mkdir -p ${DEPLOY_ROOT}/staging
                    cp -r dist/. ${DEPLOY_ROOT}/staging/
                    node scripts/smoke.js ${DEPLOY_ROOT}/staging 3001
                '''
            }
        }

        stage('Approve Production') {
            when { branch 'main' }
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    input message: 'Deploy to production?', ok: 'Deploy'
                }
            }
        }

        stage('Deploy to Production') {
            when { branch 'main' }
            steps {
                sh '''
                    rm -rf ${DEPLOY_ROOT}/production && mkdir -p ${DEPLOY_ROOT}/production
                    cp -r dist/. ${DEPLOY_ROOT}/production/
                    node scripts/smoke.js ${DEPLOY_ROOT}/production 3002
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
