
void FUN_0e08c754(void)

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
  
  uVar3 = DAT_0e08c83c;
  uVar2 = DAT_0e08c838;
  uVar1 = DAT_0e08c834;
  do {
    iVar4 = FUN_0e088918(uVar1);
    if (iVar4 == 0) {
      iVar4 = FUN_0e088918(uVar2);
      if (iVar4 != 0) {
        if (*(code **)(DAT_0e08c844 + 0x28) != (code *)0x0) {
          (**(code **)(DAT_0e08c844 + 0x28))();
        }
        uVar6 = 0;
        uVar5 = uVar2;
        goto LAB_0e08c782;
      }
      iVar4 = FUN_0e088918(uVar3);
      if (iVar4 == 0) {
        iVar4 = FUN_0e088918(DAT_0e08c850);
        if (iVar4 == 0) {
          iVar4 = FUN_0e088918(DAT_0e08c858);
          if (iVar4 != 0) {
            FUN_0e08891e(DAT_0e08c85c);
            iVar4 = FUN_0e088918();
            if (9 < iVar4) {
              if (*(code **)(DAT_0e08c844 + 0x38) != (code *)0x0) {
                (**(code **)(DAT_0e08c844 + 0x38))();
              }
              FUN_0e08892e(DAT_0e08c858,0);
              uVar5 = DAT_0e08c85c;
              uVar6 = extraout_r1_01;
              goto LAB_0e08c782;
            }
          }
        }
        else {
          FUN_0e08891e(DAT_0e08c854);
          iVar4 = FUN_0e088918();
          if (9 < iVar4) {
            if (*(code **)(DAT_0e08c844 + 0x34) != (code *)0x0) {
              (**(code **)(DAT_0e08c844 + 0x34))();
            }
            FUN_0e08892e(DAT_0e08c850,0);
            uVar5 = DAT_0e08c854;
            uVar6 = extraout_r1_00;
            goto LAB_0e08c782;
          }
        }
      }
      else {
        FUN_0e08891e(DAT_0e08c848);
        iVar4 = FUN_0e088918();
        if (99 < iVar4) {
          if (*(code **)(DAT_0e08c844 + 0x2c) != (code *)0x0) {
            (**(code **)(DAT_0e08c844 + 0x2c))();
            FUN_0e08892e(uVar3,0);
            FUN_0e08892e(DAT_0e08c848);
          }
          *DAT_0e08c84c = 0;
        }
      }
    }
    else {
      FUN_0e08891e(DAT_0e08c840);
      iVar4 = FUN_0e088918();
      if (1 < iVar4) {
        FUN_0e08c52c(0);
        FUN_0e08892e(uVar1,0);
        uVar5 = DAT_0e08c840;
        uVar6 = extraout_r1;
LAB_0e08c782:
        FUN_0e08892e(uVar5,uVar6);
      }
    }
    thunk_FUN_0e07e2c0(0x20,0);
  } while( true );
}

