
void FUN_0e08c844(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 extraout_r1;
  undefined4 uVar6;
  undefined4 extraout_r1_00;
  undefined4 extraout_r1_01;
  
  uVar3 = DAT_0e08c92c;
  uVar2 = DAT_0e08c928;
  uVar1 = DAT_0e08c924;
  do {
    iVar4 = FUN_0e088a08(uVar1);
    if (iVar4 == 0) {
      iVar4 = FUN_0e088a08(uVar2);
      if (iVar4 != 0) {
        if (*(code **)(DAT_0e08c934 + 0x28) != (code *)0x0) {
          (**(code **)(DAT_0e08c934 + 0x28))();
        }
        uVar6 = 0;
        uVar5 = uVar2;
        goto LAB_0e08c872;
      }
      iVar4 = FUN_0e088a08(uVar3);
      if (iVar4 == 0) {
        iVar4 = FUN_0e088a08(DAT_0e08c940);
        if (iVar4 == 0) {
          iVar4 = FUN_0e088a08(DAT_0e08c948);
          if (iVar4 != 0) {
            FUN_0e088a0e(DAT_0e08c94c);
            iVar4 = FUN_0e088a08();
            if (9 < iVar4) {
              if (*(code **)(DAT_0e08c934 + 0x38) != (code *)0x0) {
                (**(code **)(DAT_0e08c934 + 0x38))();
              }
              FUN_0e088a1e(DAT_0e08c948,0);
              uVar5 = DAT_0e08c94c;
              uVar6 = extraout_r1_01;
              goto LAB_0e08c872;
            }
          }
        }
        else {
          FUN_0e088a0e(DAT_0e08c944);
          iVar4 = FUN_0e088a08();
          if (9 < iVar4) {
            if (*(code **)(DAT_0e08c934 + 0x34) != (code *)0x0) {
              (**(code **)(DAT_0e08c934 + 0x34))();
            }
            FUN_0e088a1e(DAT_0e08c940,0);
            uVar5 = DAT_0e08c944;
            uVar6 = extraout_r1_00;
            goto LAB_0e08c872;
          }
        }
      }
      else {
        FUN_0e088a0e(DAT_0e08c938);
        iVar4 = FUN_0e088a08();
        if (99 < iVar4) {
          if (*(code **)(DAT_0e08c934 + 0x2c) != (code *)0x0) {
            (**(code **)(DAT_0e08c934 + 0x2c))();
            FUN_0e088a1e(uVar3,0);
            FUN_0e088a1e(DAT_0e08c938);
          }
          *DAT_0e08c93c = 0;
        }
      }
    }
    else {
      FUN_0e088a0e(DAT_0e08c930);
      iVar4 = FUN_0e088a08();
      if (1 < iVar4) {
        FUN_0e08c61c(0);
        FUN_0e088a1e(uVar1,0);
        uVar5 = DAT_0e08c930;
        uVar6 = extraout_r1;
LAB_0e08c872:
        FUN_0e088a1e(uVar5,uVar6);
      }
    }
    thunk_FUN_0e07e2f8(0x20,0);
  } while( true );
}

