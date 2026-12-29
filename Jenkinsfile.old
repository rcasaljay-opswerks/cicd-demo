pipeline {
    agent any
    stages {
    stage('Test') {
        steps { sh 'docker build --target test -t myapp-test:${BUILD_NUMBER} .' }
    }
    stage('Build image') {
        steps { sh 'docker build -t myapp:${BUILD_NUMBER} .' }
    }
    stage('Deploy') {
        when { branch 'main' }
        steps {
        script {
            env.PREVIOUS_IMAGE = sh(
            script: "docker inspect --format '{{.Config.Image}}' myapp 2>/dev/null || true",
            returnStdout: true
            ).trim()
        }
        sh 'docker rm -f myapp || true'
        sh 'docker run -d --name myapp --network cicd-lab -p 8081:8000 myapp:${BUILD_NUMBER}'
        }
    }
    stage('Verify') {
        when { branch 'main' }
        steps {
        sh '''
            for i in $(seq 1 15); do
            if curl -fs http://myapp:8000/health > /dev/null; then echo healthy; exit 0; fi
            echo "waiting ($i/15)"; sleep 2
            done
            echo "app never became healthy"; exit 1
        '''
        }
    }
    }
    post {
    failure {
        script {
        if (env.BRANCH_NAME == 'main' && env.PREVIOUS_IMAGE) {
            sh '''
            docker rm -f myapp || true
            docker run -d --name myapp --network cicd-lab -p 8081:8000 "$PREVIOUS_IMAGE"
            '''
            echo "Rolled back to ${env.PREVIOUS_IMAGE}"
        }
        }
    }
    }
}
