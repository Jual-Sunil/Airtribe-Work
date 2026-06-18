import json
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Issue, CriticalIssue, LowPriorityIssue, Reporter

ISSUES_FILE = "issues.json"
REPORTERS_FILE = "reporters.json"


# storage helpers

def load_reporters():
    """Load all reporters from the JSON file."""
    if not os.path.exists(REPORTERS_FILE):
        return []
    with open(REPORTERS_FILE, "r") as f:
        return json.load(f)


def save_reporters(reporters):
    """Write the reporters list back to the JSON file."""
    with open(REPORTERS_FILE, "w") as f:
        json.dump(reporters, f, indent=2)


def load_issues():
    """Load all issues from the JSON file."""
    if not os.path.exists(ISSUES_FILE):
        return []
    with open(ISSUES_FILE, "r") as f:
        return json.load(f)


def save_issues(issues):
    """Write the issues list back to the JSON file."""
    with open(ISSUES_FILE, "w") as f:
        json.dump(issues, f, indent=2)


# reporter views

@csrf_exempt
@require_http_methods(["GET", "POST"])
def reporters_view(request):
    """Handle listing and creating reporters."""
    try:
        if request.method == "POST":
            return create_reporter(request)
        return list_reporters(request)
    except Exception:
        return JsonResponse({"error": "Something went wrong"}, status=500)


def create_reporter(request):
    """Parse the request body, validate, and save a new reporter."""
    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON body"}, status=400)

    reporters = load_reporters()
    new_id = (max((r["id"] for r in reporters), default=0)) + 1

    try:
        reporter = Reporter(
            id=new_id,
            name=body.get("name", ""),
            email=body.get("email", ""),
            team=body.get("team", ""),
        )
        reporter.validate()
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)

    reporters.append(reporter.to_dict())
    save_reporters(reporters)
    return JsonResponse(reporter.to_dict(), status=201)


def list_reporters(request):
    """Return all reporters, or a single one if ?id= is provided."""
    reporters = load_reporters()
    reporter_id = request.GET.get("id")

    if reporter_id is not None:
        try:
            reporter_id = int(reporter_id)
        except ValueError:
            return JsonResponse({"error": "id must be an integer"}, status=400)

        match = next((r for r in reporters if r["id"] == reporter_id), None)
        if match is None:
            return JsonResponse({"error": "Reporter not found"}, status=404)
        return JsonResponse(match, status=200)

    return JsonResponse(reporters, safe=False, status=200)


# issue views

@csrf_exempt
@require_http_methods(["GET", "POST"])
def issues_view(request):
    """Handle listing and creating issues."""
    try:
        if request.method == "POST":
            return create_issue(request)
        return list_issues(request)
    except Exception:
        return JsonResponse({"error": "Something went wrong"}, status=500)


def create_issue(request):
    """Parse the request body, pick the right Issue subclass, validate, and save."""
    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON body"}, status=400)

    issues = load_issues()
    new_id = (max((i["id"] for i in issues), default=0)) + 1
    priority = body.get("priority", "")

    if priority == "critical":
        IssueClass = CriticalIssue
    elif priority == "low":
        IssueClass = LowPriorityIssue
    else:
        IssueClass = Issue

    try:
        issue = IssueClass(
            id=new_id,
            title=body.get("title", ""),
            description=body.get("description", ""),
            status=body.get("status", "open"),
            priority=priority,
            reporter_id=body.get("reporter_id"),
            created_at=body.get("created_at"),
        )
        issue.validate()
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)

    data = issue.to_dict()
    issues.append(data)
    save_issues(issues)

    response_data = {**data, "message": issue.describe()}
    return JsonResponse(response_data, status=201)


def list_issues(request):
    """Return all issues, filtered by ?id= or ?status= when provided."""
    issues = load_issues()

    issue_id = request.GET.get("id")
    status = request.GET.get("status")

    if issue_id is not None:
        try:
            issue_id = int(issue_id)
        except ValueError:
            return JsonResponse({"error": "id must be an integer"}, status=400)

        match = next((i for i in issues if i["id"] == issue_id), None)
        if match is None:
            return JsonResponse({"error": "Issue not found"}, status=404)
        return JsonResponse(match, status=200)

    if status is not None:
        filtered = [i for i in issues if i["status"] == status]
        return JsonResponse(filtered, safe=False, status=200)

    return JsonResponse(issues, safe=False, status=200)