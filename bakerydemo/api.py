from wagtail.api.v2.views import PagesAPIViewSet
from wagtail.api.v2.router import WagtailAPIRouter
from wagtail.images.api.v2.views import ImagesAPIViewSet
from wagtail.documents.api.v2.views import DocumentsAPIViewSet


class OriginalFindRedirectMixin:
    """`/find/` 리다이렉트를 원본(Wagtail 2.16)처럼 상세 주소만으로 보낸다(D-2).

    Wagtail 4+는 남은 쿼리 문자열을 붙여 보내서, 쿼리가 비어도 주소 끝에 `?`가 생긴다.
    """

    def find_view(self, request):
        response = super().find_view(request)
        response["Location"] = response["Location"].split("?", 1)[0]
        return response


class BakeryPagesAPIViewSet(OriginalFindRedirectMixin, PagesAPIViewSet):
    pass


class BakeryImagesAPIViewSet(OriginalFindRedirectMixin, ImagesAPIViewSet):
    pass


class BakeryDocumentsAPIViewSet(OriginalFindRedirectMixin, DocumentsAPIViewSet):
    pass


# Create the router. "wagtailapi" is the URL namespace
api_router = WagtailAPIRouter('wagtailapi')

# Add the three endpoints using the "register_endpoint" method.
# The first parameter is the name of the endpoint (eg. pages, images). This
# is used in the URL of the endpoint
# The second parameter is the endpoint class that handles the requests
api_router.register_endpoint('pages', BakeryPagesAPIViewSet)
api_router.register_endpoint('images', BakeryImagesAPIViewSet)
api_router.register_endpoint('documents', BakeryDocumentsAPIViewSet)
