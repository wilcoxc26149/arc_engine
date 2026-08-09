pipeline {
  // Built-in Docker controller is Linux — bat stages need the Windows host agent.
  agent { label 'windows-host' }

  environment {
    PYTHONUNBUFFERED = '1'
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Setup') {
      steps {
        bat '''
          if not exist .venv (
            python -m venv .venv
          )
          call .venv\\Scripts\\activate.bat
          python -m pip install -U pip
          pip install -r requirements.txt
        '''
      }
    }

    stage('Validate world') {
      steps {
        bat '''
          call .venv\\Scripts\\activate.bat
          python -u scripts\\validate_world.py
        '''
      }
    }

    stage('Unit tests') {
      steps {
        bat '''
          call .venv\\Scripts\\activate.bat
          python -m pytest -q
        '''
      }
    }

    stage('Traversal smoke') {
      steps {
        bat '''
          call .venv\\Scripts\\activate.bat
          python -u scripts\\smoke_traversal.py
        '''
      }
    }

    stage('Archive') {
      steps {
        archiveArtifacts artifacts: 'artifacts/traversal-report.txt', fingerprint: true
      }
    }
  }

  post {
    failure {
      echo 'ArcEngine CI failed. Check world modules/schema/links, unit tests, or smoke path.'
    }
  }
}
