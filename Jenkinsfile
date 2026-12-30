pipeline {
    agent any

    stages {
        stage('Test') {
            steps {
                sh 'docker build --target test -t myapp-test:${BUILD_NUMBER} .'
            }
        }
        stage('Build image') {
            steps {
                sh 'docker build -t myapp:${BUILD_NUMBER} .'
            }
        }
        stage('Deploy') {
            when { branch 'main' }
            steps {
                // Remember the running image (empty on first deploy) so post can roll back to it
                sh '''
                    docker inspect --format '{{.Config.Image}}' myapp > .previous_image 2>/dev/null || : > .previous_image
                    echo "Previous image: $(cat .previous_image)"
                '''
                sh '''
                    if docker ps -a --format '{{.Names}}' | grep -qx myapp; then
                        docker rm -f myapp
                    else
                        echo "No existing myapp container to remove"
                    fi
                '''
                // Ensure the network exists before running the container
                sh '''
                    if docker network ls --format '{{.Name}}' | grep -qx cicd-lab; then
                        echo "Network cicd-lab already exists"
                    else
                        docker network create cicd-lab
                    fi
                '''
                sh 'docker run -d --name myapp --network cicd-lab -p 8081:8000 myapp:${BUILD_NUMBER}'
            }
        }
        stage('Verify') {
            when { branch 'main' }
            steps {
                timeout(time: 2, unit: 'MINUTES') {
                    sh 'curl -fs --retry 15 --retry-delay 2 --retry-connrefused http://myapp:8000/health'
                }
            }
        }
    }

    post {
        failure {
            script {
                if (env.BRANCH_NAME == 'main' && fileExists('.previous_image')) {
                    sh '''
                        PREVIOUS_IMAGE=$(cat .previous_image)
                        if [ -n "$PREVIOUS_IMAGE" ]; then
                            docker rm -f myapp || true
                            docker run -d --name myapp --network cicd-lab -p 8081:8000 "$PREVIOUS_IMAGE"
                            echo "Rolled back to $PREVIOUS_IMAGE"
                        else
                            echo "No previous image to roll back to"
                        fi
                    '''
                }
            }
            withCredentials([string(credentialsId: 'notif-webhook', variable: 'WEBHOOK_URL')]) {
                sh '''
                    curl -s -X POST -H 'Content-Type: application/json' \
                    -d "{\\"text\\": \\"FAILED: ${JOB_NAME} #${BUILD_NUMBER} - ${BUILD_URL}\\"}" \
                    "$WEBHOOK_URL" || true
                '''
            }
        }
        fixed {
            withCredentials([string(credentialsId: 'notif-webhook', variable: 'WEBHOOK_URL')]) {
            sh '''
                curl -s -X POST -H 'Content-Type: application/json' \
                -d "{\\"text\\": \\"RECOVERED: ${JOB_NAME} #${BUILD_NUMBER}\\"}" \
                "$WEBHOOK_URL" || true
            '''
            }
        }
        cleanup {
            sh 'docker image rm -f myapp-test:${BUILD_NUMBER} || true'
        }
    }
}
