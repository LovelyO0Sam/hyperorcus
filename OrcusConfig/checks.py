def _smoothing_checks(cpu, xfer):
    values = {}
    page = 0
    fault = False
    fine = False

    def original(arm):
        nonlocal page
        page = 0
        values.update({(6,107):32, (12,77):stock, (24,84):stock})
        if fine: values[5,68]=68+(variant==1 or mode==2)
        return 0x1234

    def write(arm):
        nonlocal page
        reg, value = arm.reg('r0'), arm.reg('r1')
        if reg == 127:
            page = value
        else:
            assert (page,reg) in values
            values[page,reg] = value
        return 1

    def read(arm):
        value = values[page,arm.reg('r0')]
        arm.uc.mem_write(arm.reg('r1'), bytes([value ^ int(fault and page == 24)]))
        return 1

    cpu.stub(sensor.DISPATCH, effect=original)
    cpu.stub(sensor.WRITE, effect=write)
    cpu.stub(sensor.READ, effect=read)
    xfer(P.SET, 0, P.FPS, 0)
    _expect(xfer(P.SET,0,48,7)[0], 0xA2, 'reject invalid preset')
    cases = 0
    for mode, high in ((2,2),(3,16),(4,144),(6,19),(7,39)):
        cpu.uc.mem_write(M.SENSOR_MODE, bytes([mode]))
        for variant in (1,2,3):
            stock = 2 if variant == 1 else high
            for setting in reversed(range(7)):
                _expect(xfer(P.SET,0,48,setting), (0xA0,bytes([0,48,setting|8])), 'pending')
                cpu.run(cpu.u32(M.RECIPE_PTR) & ~1, mode, variant)
                smooth = 2 if setting == 6 else (stock,2,0)[setting%3]
                if setting == 1 and mode < 4:
                    smooth = stock
                _expect((list(values.values()),page), ([0 if 3<=setting<=5 else 32,smooth,stock if setting==1 else smooth],0),'SPI')
                _expect(xfer(P.GET,0,48)[1][2],setting|16,'verified')
                cases += 1
    fault = True
    xfer(P.SET,0,48,5)
    cpu.run(cpu.u32(M.RECIPE_PTR) & ~1, mode, variant)
    _expect((xfer(P.GET,0,48)[1][2],list(values.values()),page),(69,[32,stock,stock],0),'fallback')
    _expect(xfer(P.SET,0,P.SAVE_ADVANCED,1)[0],0xA2,'reject failed save')
    fault=False
    fine=True
    _expect(xfer(P.SET,0,48,8,145)[0],0xa2,'smooth bounds')
    for bad in (0,7,41,64,105,128,255):
        _expect(xfer(P.SET,0,48,bad,0)[0],0xa2,'fine bounds')
    for mode in (2,3,4,6,7):
        cpu.uc.mem_write(M.SENSOR_MODE,bytes([mode]))
        for variant in (1,2,3):
            for dz,smooth,clear in ((0,0,0),(1,2,1),(16,39,1),(32,144,0)):
                code=8+dz+64*clear
                _expect(xfer(P.SET,0,48,code,smooth)[1][2:],bytes([15,code,smooth]),'fine set')
                cpu.run(cpu.u32(M.RECIPE_PTR)&~1, mode, variant)
                _expect(xfer(P.GET,0,48)[1][2:],bytes([23,code,smooth]),'fine verified')
                _expect((list(values.values()),page),([dz,smooth,smooth,68+(variant==1 or mode==2)-64*clear],0),'fine SPI')
                cases+=1
    return cases


