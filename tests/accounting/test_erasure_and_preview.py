from io import BytesIO
from pathlib import Path

from PIL import Image

from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.domain.accounting_decisions import CropBox
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.utilities.accounting.preview import preview
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, pdf, photo
from tests.business_closures.closure_world import open_closure_world
from tests.e2e.harness_settings import E2E_ENVIRONMENT


def test_pdf_crop_from_static_original_is_only_a_raster() -> None:
    region = CropBox.model_validate(
        {"page": 1, "top": 0, "left": 0, "bottom": 200, "right": 200}
    )
    crop = preview(AccountingMediaType.PDF, pdf(), region)
    with Image.open(BytesIO(crop)) as result:
        assert (
            result.format == "PNG"
            and 0 < result.width < 500
            and 0 < result.height < 500
        )


def test_business_closure_erases_files_and_accounting_state(tmp_path: Path) -> None:
    with open_closure_world(
        {**E2E_ENVIRONMENT, "RECORDINGS_DIRECTORY": str(tmp_path)}
    ) as world:
        w = world.workshop
        tenant = BusinessId(world.business_b)
        enable_documents(w.container, tenant)
        reply = w.client.post(
            f"/v1/businesses/{tenant}/documents",
            headers=world.owner_b,
            json={"media_type": "image/png", "data_base64": encoded(photo())},
        )
        assert reply.status_code == 201, reply.text
        doc = AccountingDocumentId(reply.json()["id"])
        vault = w.container.adapters.accounting_vault()
        assert b"".join(vault.read(tenant, doc) or ()) == photo()
        world.close_b()
        w.clock.advance(31 * 86400)
        world.tick("queue_business_deletions")
        w.run_queued_jobs()
        assert vault.read(tenant, doc) is None
        left = world.rows_of(world.business_b)
        assert "accounting_documents" not in left and "accounting_settings" not in left
