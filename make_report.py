import zipfile, re
from xml.sax.saxutils import escape

SRC = 'LAB Temp T5.dotx'
OUT = 'DevOps_Lab_7_CICD_Report.docx'

def rd(p):
    with open(p, encoding='utf8') as f:
        return f.read().rstrip('\n')

def run(t, b=False, code=False, i=False):
    rpr = ''
    if code:
        rpr += '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
    if b: rpr += '<w:b/>'
    if i: rpr += '<w:i/>'
    if code: rpr += '<w:sz w:val="18"/>'
    rpr = f'<w:rPr>{rpr}</w:rPr>' if rpr else ''
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'

def para(t='', style=None, b=False, jc=None, keep=False):
    ppr = ''
    if style: ppr += f'<w:pStyle w:val="{style}"/>'
    if keep: ppr += '<w:keepNext/>'
    if jc: ppr += f'<w:jc w:val="{jc}"/>'
    ppr = f'<w:pPr>{ppr}</w:pPr>' if ppr else ''
    return f'<w:p>{ppr}{run(t, b=b) if t else ""}</w:p>'

def bullet(t):
    return ('<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:ind w:left="720" w:hanging="360"/></w:pPr>'
            + run('•  ' + t) + '</w:p>')

def code(text):
    out = []
    lines = text.split('\n')
    for n, l in enumerate(lines):
        shd = '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
        ppr = f'<w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>{shd}</w:pPr>'
        out.append(f'<w:p>{ppr}{run(l if l else " ", code=True)}</w:p>')
    out.append(para())
    return ''.join(out)

def table(rows, widths):
    x = '<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/></w:tblPr><w:tblGrid>'
    x += ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths) + '</w:tblGrid>'
    for ri, r in enumerate(rows):
        x += '<w:tr>'
        for ci, c in enumerate(r):
            shd = '<w:shd w:val="clear" w:color="auto" w:fill="D9E2F3"/>' if ri == 0 else ''
            x += (f'<w:tc><w:tcPr><w:tcW w:w="{widths[ci]}" w:type="dxa"/>{shd}</w:tcPr>'
                  f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>{run(c, b=(ri == 0))}</w:p></w:tc>')
        x += '</w:tr>'
    return x + '</w:tbl>' + para()

H1 = lambda t: para(t, 'Heading1')
H2 = lambda t: para(t, 'Heading2')

body = ''
# Cover page (uses first-page header with letterhead)
body += para() * 6
body += para('DevOps Laboratory', 'Title', jc='center')
body += para('Lab 7: CI/CD Pipelines using Jenkins and GitHub Actions', 'Subtitle', jc='center')
body += para('with Automated Build and Deployment Stages', jc='center')
body += '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'

body += H1('1. Aim')
body += para('To design and implement Continuous Integration / Continuous Delivery (CI/CD) pipelines using both Jenkins and GitHub Actions, with automated test, build, containerisation and deployment stages.')

body += H1('2. Objectives')
for t in ['Understand the CI/CD workflow and the role of pipeline-as-code.',
          'Create a declarative Jenkins pipeline (Jenkinsfile) with build and deployment stages.',
          'Create a GitHub Actions workflow with build, publish and deploy jobs.',
          'Add a manual approval gate before production deployment.',
          'Compare the two CI/CD tools.']:
    body += bullet(t)

body += H1('3. Tools and Technologies')
body += table([['Tool', 'Purpose'],
               ['Node.js 20', 'Sample application runtime and test runner (node:test)'],
               ['Git / GitHub', 'Source control and hosting of GitHub Actions workflow'],
               ['GitHub Actions', 'Cloud-hosted CI/CD pipeline'],
               ['Jenkins', 'Self-hosted CI/CD server using a Jenkinsfile'],
               ['Docker', 'Packaging the application as a container image'],
               ['GHCR / Docker Hub', 'Container image registries']], [2600, 6760])

body += H1('4. Application and Project Structure')
body += para('A minimal Node.js HTTP service exposes "/" (greeting) and "/health" (JSON status). Automated tests validate both endpoints, and a build script copies the sources to a dist/ folder that is archived as the build artifact.')
body += code(
"Lab-7/\n"
"├── .github/workflows/ci-cd.yml   # GitHub Actions pipeline\n"
"├── Jenkinsfile                   # Jenkins pipeline\n"
"├── Dockerfile                    # Container image\n"
"├── package.json\n"
"├── scripts/build.js              # Build step\n"
"├── src/app.js, src/server.js     # Application\n"
"└── test/app.test.js              # Automated tests")

body += H1('5. Pipeline Design')
body += table([['Stage', 'Jenkins', 'GitHub Actions'],
               ['Checkout', 'checkout scm', 'actions/checkout'],
               ['Test', 'npm test', 'npm test (Node 18 and 20 matrix)'],
               ['Build', 'npm run build + archiveArtifacts', 'npm run build + upload-artifact'],
               ['Containerise', 'docker.build / push (Docker Hub)', 'build-push-action (GHCR)'],
               ['Deploy Staging', 'docker run + /health check', 'Job with "staging" environment'],
               ['Approval', 'input step', 'Required reviewers on "production" environment'],
               ['Deploy Production', 'docker run on port 3000', 'Job with "production" environment']],
              [2000, 3500, 3860])

body += H1('6. Implementation')
body += H2('6.1 Application Tests (test/app.test.js)')
body += code(rd('test/app.test.js'))
body += H2('6.2 Dockerfile')
body += code(rd('Dockerfile'))
body += H2('6.3 GitHub Actions Workflow (.github/workflows/ci-cd.yml)')
body += para('The workflow triggers on pushes and pull requests to main. Pull requests only run the build-and-test job; pushes to main additionally publish the image and deploy to staging and then production.')
body += code(rd('.github/workflows/ci-cd.yml'))
body += H2('6.4 Jenkins Pipeline (Jenkinsfile)')
body += para('Jenkins setup: install the Pipeline, NodeJS and Docker Pipeline plugins; configure a NodeJS tool named node20; add Docker Hub credentials with ID dockerhub-credentials; create a Multibranch Pipeline job pointing to the repository.')
body += code(rd('Jenkinsfile'))

body += H1('7. Execution and Output')
body += H2('7.1 Local test run')
body += para('Command: npm test')
body += code(
"TAP version 13\n"
"# Subtest: GET /health returns ok\n"
"ok 1 - GET /health returns ok\n"
"# Subtest: GET / returns greeting\n"
"ok 2 - GET / returns greeting\n"
"1..2\n"
"# tests 2\n"
"# pass 2\n"
"# fail 0")
body += H2('7.2 Local build')
body += para('Command: npm run build')
body += code('Build complete -> dist/')
body += H2('7.3 Pipeline runs')
body += para('Paste screenshots here after running the pipelines:')
body += bullet('GitHub Actions: Actions tab showing all jobs green (build-and-test, docker-publish, deploy-staging, deploy-production).')
body += bullet('Jenkins: Stage View of a successful build, including the "Approve Production" input step.')
body += para()

body += H1('8. Comparison')
body += table([['Aspect', 'Jenkins', 'GitHub Actions'],
               ['Hosting', 'Self-hosted, needs maintenance', 'Managed by GitHub'],
               ['Configuration', 'Jenkinsfile (Groovy)', 'YAML workflow'],
               ['Extensibility', 'Large plugin ecosystem', 'Marketplace actions'],
               ['Approvals', 'input step', 'Environment protection rules'],
               ['Secrets', 'Credentials store', 'Repository / environment secrets']],
              [2000, 3680, 3680])

body += H1('9. Conclusion')
body += para('CI/CD pipelines were created with both Jenkins and GitHub Actions. Every change is automatically tested and built, packaged as a Docker image, deployed to staging, and promoted to production after approval. This removes manual steps, gives fast feedback on failures and makes releases repeatable.')

z = zipfile.ZipFile(SRC)
out = zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED)
for item in z.infolist():
    data = z.read(item.filename)
    if item.filename == '[Content_Types].xml':
        data = data.decode('utf8').replace('wordprocessingml.template.main+xml', 'wordprocessingml.document.main+xml').encode('utf8')
    elif item.filename == 'word/header1.xml':
        s = data.decode('utf8').replace('&lt;subject&gt;', 'DevOps').replace('&lt;number&gt;', '7')
        data = s.encode('utf8')
    elif item.filename == 'word/document.xml':
        s = data.decode('utf8')
        i = s.index('<w:body>') + len('<w:body>')
        j = s.index('<w:sectPr')
        s = s[:i] + body + s[j:]
        data = s.encode('utf8')
    out.writestr(item, data)
out.close()
print('wrote', OUT)

