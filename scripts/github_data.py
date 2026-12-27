"""Read the public GitHub numbers the README charts are drawn from."""
import json
import os
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from urllib.request import Request, urlopen

LOCAL = timezone(timedelta(hours=-4))  # Bolivia
FEATURED = "encorp-task-api-rust"
# Markup and styles would bury the programming languages.
SKIP = {"HTML", "CSS", "SCSS", "Sass", "Less", "Blade", "MDX", "Dockerfile"}
HISTORY_PAGES = 5


def graphql(query, **variables):
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "User-Agent": "profile-readme",
        },
    )
    with urlopen(request, timeout=60) as response:
        reply = json.load(response)
    if errors := reply.get("errors"):
        raise RuntimeError(errors[0]["message"])
    return reply["data"]


def repositories(user):
    query = """query($user:String!,$after:String){user(login:$user){repositories(
      first:50,after:$after,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){
        pageInfo{hasNextPage endCursor}
        nodes{name stargazerCount primaryLanguage{name}
          languages(first:20){edges{size node{name}}}}}}}"""
    after, found = None, []
    while True:
        page = graphql(query, user=user, after=after)["user"]["repositories"]
        found += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return found
        after = page["pageInfo"]["endCursor"]


def calendar(user, years):
    """Return {ISO date: contributions} for every year on GitHub."""
    parts = " ".join(
        f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z")'
        "{contributionCalendar{weeks{contributionDays{date contributionCount}}}}"
        for y in years
    )
    reply = graphql(f"query($user:String!){{user(login:$user){{{parts}}}}}", user=user)["user"]
    return {
        day["date"]: day["contributionCount"]
        for year in reply.values()
        for week in year["contributionCalendar"]["weeks"]
        for day in week["contributionDays"]
    }


def streaks(days, today):
    """Return (current, longest). A day still at zero today does not break the run."""
    run = longest = 0
    for day in sorted(d for d in days if d <= today):
        run = run + 1 if days[day] else (run if day == today else 0)
        longest = max(longest, run)
    return run, longest


def commit_hours(user, user_id, names, since):
    """Count public commits by local hour of day."""
    query = """query($user:String!,$repo:String!,$id:ID!,$since:GitTimestamp!,$after:String){
      repository(owner:$user,name:$repo){defaultBranchRef{target{... on Commit{
        history(first:100,after:$after,since:$since,author:{id:$id}){
          pageInfo{hasNextPage endCursor} nodes{committedDate}}}}}}}"""
    hours = Counter()
    for name in names:
        after = None
        for _ in range(HISTORY_PAGES):
            branch = graphql(query, user=user, repo=name, id=user_id, since=since, after=after)[
                "repository"]["defaultBranchRef"]
            if not branch:
                break
            history = branch["target"]["history"]
            for commit in history["nodes"]:
                stamp = datetime.fromisoformat(commit["committedDate"].replace("Z", "+00:00"))
                hours[stamp.astimezone(LOCAL).hour] += 1
            if not history["pageInfo"]["hasNextPage"]:
                break
            after = history["pageInfo"]["endCursor"]
    return [hours[h] for h in range(24)]


def profile_views(user):
    """Read the counter; it is slow at times, so a miss is not an error."""
    try:
        request = Request(f"https://komarev.com/ghpvc/?username={user}", headers={"User-Agent": "profile-readme"})
        with urlopen(request, timeout=40) as response:
            numbers = re.findall(r">([\d,]+)</text>", response.read().decode())
        return int(numbers[-1].replace(",", ""))
    except (OSError, IndexError, ValueError):
        return None


def build_state(user):
    """Return the result of the featured repository's last finished build on main."""
    try:
        request = Request(
            f"https://api.github.com/repos/{user}/{FEATURED}/actions/workflows/verificar.yml/runs"
            "?branch=main&status=completed&per_page=1",
            headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"})
        with urlopen(request, timeout=30) as response:
            return json.load(response)["workflow_runs"][0]["conclusion"]
    except (OSError, LookupError):
        return None


def load(user):
    now = datetime.now(LOCAL)
    today, since = now.date().isoformat(), now - timedelta(days=365)
    me = graphql(
        """query($user:String!,$since:DateTime!,$featured:String!){
          user(login:$user){id followers{totalCount}
            contributionsCollection(from:$since){contributionYears
              commitContributionsByRepository(maxRepositories:100){
                repository{name isPrivate owner{login} primaryLanguage{name}} contributions{totalCount}}}}
          repository(owner:$user,name:$featured){pushedAt languages(first:5){edges{size node{name}}}
            defaultBranchRef{target{... on Commit{history{totalCount}}}}}}""",
        user=user, since=since.isoformat(), featured=FEATURED)
    repos = repositories(user)
    collection = me["user"]["contributionsCollection"]
    days = calendar(user, collection["contributionYears"])
    current, longest = streaks(days, today)

    size, by_repo, by_commit, active = Counter(), Counter(), Counter(), []
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            if edge["node"]["name"] not in SKIP:
                size[edge["node"]["name"]] += edge["size"]
        if repo["primaryLanguage"]:
            by_repo[repo["primaryLanguage"]["name"]] += 1
    for item in collection["commitContributionsByRepository"]:
        repo = item["repository"]
        if repo["isPrivate"]:
            continue
        if repo["primaryLanguage"]:
            by_commit[repo["primaryLanguage"]["name"]] += item["contributions"]["totalCount"]
        if repo["owner"]["login"].lower() == user.lower():
            active.append(repo["name"])

    featured = me["repository"]
    head = featured["defaultBranchRef"]["target"]
    first = (date.fromisoformat(today) - timedelta(days=364)).isoformat()
    return {
        "today": today,
        "followers": me["user"]["followers"]["totalCount"],
        "repos": len(repos),
        "stars": sum(repo["stargazerCount"] for repo in repos),
        "views": profile_views(user),
        "total": sum(n for d, n in days.items() if d <= today),
        "since": min(d for d, n in days.items() if n),
        "current": current,
        "longest": longest,
        "year": [days.get(d, 0) for d in sorted(days) if first <= d <= today],
        "size": dict(size.most_common()),
        "by_repo": dict(by_repo.most_common()),
        "by_commit": dict(by_commit.most_common()),
        "hours": commit_hours(user, me["user"]["id"], active, since.isoformat()),
        "featured": {
            "commits": head["history"]["totalCount"],
            "state": build_state(user),
            "pushed": featured["pushedAt"][:10],
            "rust": next((e["size"] for e in featured["languages"]["edges"] if e["node"]["name"] == "Rust"), 0),
        },
    }
