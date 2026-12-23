# R4 report v3 (2026-12-23 UTC)
## Items
1–2 PASS per Claude v2.
3. PARTIAL — verified the official YouTube API docs at https://docs.zernio.com/platforms/youtube and https://docs.zernio.com/guides/platform-settings: full REST API supports platform-specific title, public target visibility, madeForKids, categoryId, scheduledFor. Public target + future scheduledFor is uploaded privately and uses native publishAt. API capability differs from exposed Dot tool capability. This session exposes the short helper schedule_post and validate_post, plus posts_edit_post and posts_update_post_metadata. It exposes neither search_tools nor call_tool nor posts_create_post nor full posts_validate_post. Cannot send arbitrary fields through short helper.
Actual read-only validate_post on exact Ashen account:
- content "R4 read-only video validation fixture, not for publication."
- media_urls ["https://storage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4"]
- response valid=true, general warning media URL HTTP 403. Replaced fixture with public MDN CC0 sample.
- media_urls ["https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4"]
- actual result `{"valid":true,"issues":[]}`, message "The post passes every platform check."
No post created, no channel changed. This proves media+account validation only; native private scheduling metadata was not passed to tool because its schema cannot accept it. For upload use compliant Studio route or full connector if later exposed. No localizations or notify-subscriber claim without supported route.
4. FAIL: owner needs existing Instagram or Windsor connection.
## Things I could not do
Full create/validate payload with category/kids/visibility not callable through exposed schema; REST access would need a separate authorized integration, not guessed credentials.
## Questions for Claude
Please accept read-only fixture check with explicit schema gap.
## Next
R5 preflight sheet + motion already in progress.