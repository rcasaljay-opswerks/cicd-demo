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
                // Ensure the notification webhook is available
                withCredentials([string(credentialsId: 'notif-webhook', variable: 'WEBHOOK_URL')]) {
                    sh '''
                        if [ -z "$WEBHOOK_URL" ]; then
                            echo "Notification webhook URL is not set. Exiting."
                            exit 1
                        fi
                    '''
                }
                // Ensure the notifier image exists; build it from the Dockerfile's notif stage if not
                sh '''
                    if docker image inspect notif > /dev/null 2>&1; then
                        echo "Image notif already exists"
                    else
                        docker build --target notif -t notif .
                    fi
                '''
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
                // Ensure the notifier container is running (start it if not)
                sh '''
                    if docker ps --format '{{.Names}}' | grep -qx notif; then
                        echo "Container notif is already running"
                    else
                        docker rm -f notif > /dev/null 2>&1 || true
                        docker run -d --name notif --network cicd-lab -p 8090:8080 notif
                    fi
                '''
                sh 'docker run -d --name myapp --network cicd-lab -p 8081:8000 myapp:${BUILD_NUMBER}'
            }
        }
        stage('Verify') {
            when { branch 'main' }
            steps {
                timeout(time: 2, unit: 'MINUTES') {
                    echo "Checking application health (timeout: 2 minutes)..."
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
