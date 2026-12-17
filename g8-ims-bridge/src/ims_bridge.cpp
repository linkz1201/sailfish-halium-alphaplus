#include <iostream>
#include <string>

#include <hidl/HidlSupport.h>
#include <hidl/Status.h>
#include <hwbinder/IPCThreadState.h>
#include <hwbinder/ProcessState.h>
#include <utils/RefBase.h>
#include <utils/StrongPointer.h>

#include <vendor/lge/hardware/vss_ims/1.0/IVssIms.h>
#include <vendor/lge/hardware/vss_ims/1.0/IVssImsCallback.h>
#include <vendor/qti/hardware/radio/ims/1.6/IImsRadio.h>
#include <vendor/qti/hardware/radio/ims/1.6/IImsRadioIndication.h>
#include <vendor/qti/hardware/radio/ims/1.6/IImsRadioResponse.h>

using android::sp;
using android::hardware::hidl_string;
using android::hardware::IPCThreadState;
using android::hardware::ProcessState;
using android::hardware::Return;

using vendor::lge::hardware::vss_ims::V1_0::IVssIms;
using vendor::lge::hardware::vss_ims::V1_0::IVssImsCallback;
using vendor::qti::hardware::radio::ims::V1_6::IImsRadio;
using vendor::qti::hardware::radio::ims::V1_6::IImsRadioIndication;
using vendor::qti::hardware::radio::ims::V1_6::IImsRadioResponse;

struct VssImsCallbackImpl : public IVssImsCallback {
Return<void> lgeImsVssIndCb(const hidl_string& ind) override {
    std::cout << "[IVssImsCallback] ind: " << ind.c_str() << std::endl;
    return Return<void>();
}
};

struct ImsRadioResponseImpl : public IImsRadioResponse {
Return<void> getRegistrationResponse_1_6(
    int32_t serial,
    int32_t errorCode,
    const vendor::qti::hardware::radio::ims::V1_6::RegistrationInfo& regInfo) override {
    std::cout << "[IImsRadioResponse] getRegistrationResponse_1_6 serial=" << serial
              << " err=" << errorCode << std::endl;
    (void)regInfo;
    return Return<void>();
}

Return<void> setConfigResponse_1_6(
    int32_t serial,
    int32_t errorCode,
    const vendor::qti::hardware::radio::ims::V1_6::ConfigInfo& configInfo) override {
    std::cout << "[IImsRadioResponse] setConfigResponse_1_6 serial=" << serial
              << " err=" << errorCode << std::endl;
    (void)configInfo;
    return Return<void>();
}
};

struct ImsRadioIndicationImpl : public IImsRadioIndication {
// Agrega aquí los overrides de IImsRadioIndication según tus headers generados
};

int main() {
ProcessState::self()->setThreadPoolMaxThreadCount(4);
ProcessState::self()->startThreadPool();

sp<IVssIms> vssIms = IVssIms::getService("default");
if (vssIms == nullptr) {
    std::cerr << "Error: no se pudo obtener IVssIms/default" << std::endl;
    return 1;
}

sp<IVssImsCallback> vssCb = new VssImsCallbackImpl();
if (!vssIms->setCallback(vssCb).isOk()) {
    std::cerr << "Error: IVssIms::setCallback fallo de transporte" << std::endl;
}

if (!vssIms->lge_ims_init().isOk()) {
    std::cerr << "Error: IVssIms::lge_ims_init fallo de transporte" << std::endl;
} else {
    std::cout << "[IVssIms] lge_ims_init() invocado correctamente" << std::endl;
}

sp<IImsRadio> imsRadio = IImsRadio::getService("imsradio0");
if (imsRadio == nullptr) {
    std::cerr << "Error: no se pudo obtener IImsRadio/imsradio0" << std::endl;
    return 1;
}

sp<IImsRadioResponse> imsResp = new ImsRadioResponseImpl();
sp<IImsRadioIndication> imsInd = new ImsRadioIndicationImpl();
if (!imsRadio->setCallback(imsResp, imsInd).isOk()) {
    std::cerr << "Error: IImsRadio::setCallback fallo de transporte" << std::endl;
}

if (!imsRadio->getImsRegistrationState(1).isOk()) {
    std::cerr << "Error: getImsRegistrationState fallo de transporte" << std::endl;
}

std::cout << "Esperando callbacks en hwbinder..." << std::endl;
IPCThreadState::self()->joinThreadPool();
return 0;
}
