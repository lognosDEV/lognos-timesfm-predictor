from backend.app.models.bayesian import ProjectBayesianEngine


def test_bn_negative_state_for_low_managerial_high_technical_high_external() -> None:
    engine = ProjectBayesianEngine()
    result = engine.infer_psf(managerial_state=0, technical_state=2, external_state=2)
    assert result.psf_state == 0
