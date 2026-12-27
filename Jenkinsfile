// Jenkins 声明式流水线：检查 → 构建镜像 → （main 分支）同机部署 → 健康检查
//
// 运行前提（细节见 docs/JENKINS.md）：
//   - Jenkins agent 为 Linux，装有 git、Docker（含 docker compose 插件）、uv、Node.js 24
//   - 仓库根目录存在 .env（可从 .env.example 复制）或用 Jenkins 环境变量注入
//   - 当前 Deploy 阶段是“Jenkins 所在机器的 docker compose 部署”；
//     如果要部署到远程服务器，请把 Deploy 阶段替换成 ssh / kubectl 等命令

pipeline {
    agent any

    options {
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Backend check') {
            steps {
                dir('toutiao-backend') {
                    sh 'uv sync --frozen'
                    sh 'uv run python -m compileall -q main.py routers crud models schemas utils cache config'
                }
            }
        }

        stage('Frontend build') {
            steps {
                dir('toutiao-frontend') {
                    sh 'npm ci'
                    sh 'npm run build'
                }
            }
        }

        stage('Docker build') {
            steps {
                sh 'docker compose build'
            }
        }

        // 只有 main 分支才部署；其他分支/PR 只做检查与构建
        stage('Deploy') {
            when {
                branch 'main'
            }
            steps {
                sh 'docker compose up -d --remove-orphans'
                sh 'curl -fsS --retry 20 --retry-delay 3 --retry-connrefused http://127.0.0.1:8080/health > /dev/null'
                sh 'curl -fsS http://127.0.0.1:8080/api/news/categories > /dev/null'
                sh 'curl -fsS --retry 5 --retry-delay 2 http://127.0.0.1:8080/ > /dev/null'
                sh 'docker compose ps'
            }
        }
    }

    post {
        success {
            echo "流水线成功：${env.BUILD_URL}"
        }
        failure {
            echo "流水线失败：${env.BUILD_URL}"
        }
        always {
            sh 'docker image prune -f > /dev/null || true'
        }
    }
}
