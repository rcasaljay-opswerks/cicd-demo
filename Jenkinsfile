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
        sh 'docker rm -f myapp || true'
        sh 'docker run -d --name myapp --network cicd-lab -p 8081:8000 myapp:${BUILD_NUMBER}'
      }
    }
  }
}
