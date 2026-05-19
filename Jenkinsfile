pipeline {
    agent any

    stages {
        stage('Install Dependencies') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }

        stage('Run Tests') {
            steps {
                sh 'pytest'
            }
        }

        stage('Run CPU Benchmark') {
            steps {
                sh 'python runner/benchmark_runner.py --config benchmarks/cpu_stress_baseline.yaml'
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'artifacts/*.json', fingerprint: true
            }
        }
    }
}