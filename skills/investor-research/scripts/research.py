"""Read public research fields for an active InvestorContactDB Pro account."""
import argparse
import json
import os
import sys
import uuid
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

PATHS = {"firms": "/firms", "people": "/people", "events": "/investment-events",
         "taxonomy": "/metadata/taxonomy", "account": "/account"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resource", choices=PATHS)
    parser.add_argument("--query")
    parser.add_argument("--country")
    parser.add_argument("--cursor")
    parser.add_argument("--id", type=uuid.UUID)
    parser.add_argument("--idempotency-key")
    args = parser.parse_args()
    path = PATHS[args.resource]
    filters = {name: value for name, value in
               (("query", args.query), ("country", args.country), ("cursor", args.cursor)) if value}
    if args.id and (args.resource not in ("firms", "people") or filters):
        parser.error("Specify an ID for a single firm or person without search filters.")
    if (args.query or args.country) and args.resource not in ("firms", "people"):
        parser.error("Query and country apply to firms and people.")
    if args.cursor and args.resource not in ("firms", "people", "events"):
        parser.error("This resource does not accept a cursor.")
    if args.id:
        path += "/" + str(args.id)
    key = os.environ.get("INVESTORS_API_KEY", "")
    if not key.strip() or any(c in key for c in "\r\n"):
        parser.error("Set INVESTORS_API_KEY.")
    operation = args.idempotency_key or str(uuid.uuid4())
    if not 8 <= len(operation) <= 128 or not all(33 <= ord(c) <= 126 for c in operation):
        parser.error("Supply an idempotency key of 8 to 128 printable characters.")
    url = "https://investorcontactdb.com/api/v1" + path
    if filters:
        url += "?" + urlencode(filters)
    request = Request(url, headers={"Authorization": "Bearer " + key, "Idempotency-Key": operation})
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            print(json.dumps(json.load(response), indent=2))
    except HTTPError as error:
        sys.exit("InvestorContactDB returned HTTP %d." % error.code)
    except (URLError, TimeoutError):
        sys.exit("InvestorContactDB could not be reached.")


if __name__ == "__main__":
    main()
