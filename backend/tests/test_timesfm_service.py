from backend.app.services.timesfm_service import TimesFMService


def test_covariate_mapping_broadcast_shape() -> None:
    covariates = TimesFMService.build_dynamic_real_covariates(psf_value=-0.2, horizon=5)
    assert len(covariates) == 5
    assert all(len(row) == 1 for row in covariates)
    assert all(row[0] == -0.2 for row in covariates)
