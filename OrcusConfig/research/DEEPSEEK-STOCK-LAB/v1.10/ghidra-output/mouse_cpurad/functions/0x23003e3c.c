
void FUN_23003e3c(void)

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
  
  uVar3 = DAT_23003f24;
  uVar2 = DAT_23003f20;
  uVar1 = DAT_23003f1c;
  do {
    iVar4 = func_0x23000000(uVar1);
    if (iVar4 == 0) {
      iVar4 = func_0x23000000(uVar2);
      if (iVar4 != 0) {
        if (*(code **)(DAT_23003f2c + 0x28) != (code *)0x0) {
          (**(code **)(DAT_23003f2c + 0x28))();
        }
        uVar6 = 0;
        uVar5 = uVar2;
        goto LAB_23003e6a;
      }
      iVar4 = func_0x23000000(uVar3);
      if (iVar4 == 0) {
        iVar4 = func_0x23000000(DAT_23003f38);
        if (iVar4 == 0) {
          iVar4 = func_0x23000000(DAT_23003f40);
          if (iVar4 != 0) {
            func_0x23000006(DAT_23003f44);
            iVar4 = func_0x23000000();
            if (9 < iVar4) {
              if (*(code **)(DAT_23003f2c + 0x38) != (code *)0x0) {
                (**(code **)(DAT_23003f2c + 0x38))();
              }
              func_0x23000016(DAT_23003f40,0);
              uVar5 = DAT_23003f44;
              uVar6 = extraout_r1_01;
              goto LAB_23003e6a;
            }
          }
        }
        else {
          func_0x23000006(DAT_23003f3c);
          iVar4 = func_0x23000000();
          if (9 < iVar4) {
            if (*(code **)(DAT_23003f2c + 0x34) != (code *)0x0) {
              (**(code **)(DAT_23003f2c + 0x34))();
            }
            func_0x23000016(DAT_23003f38,0);
            uVar5 = DAT_23003f3c;
            uVar6 = extraout_r1_00;
            goto LAB_23003e6a;
          }
        }
      }
      else {
        func_0x23000006(DAT_23003f30);
        iVar4 = func_0x23000000();
        if (99 < iVar4) {
          if (*(code **)(DAT_23003f2c + 0x2c) != (code *)0x0) {
            (**(code **)(DAT_23003f2c + 0x2c))();
            func_0x23000016(uVar3,0);
            func_0x23000016(DAT_23003f30);
          }
          *DAT_23003f34 = 0;
        }
      }
    }
    else {
      func_0x23000006(DAT_23003f28);
      iVar4 = func_0x23000000();
      if (1 < iVar4) {
        FUN_23003c14(0);
        func_0x23000016(uVar1,0);
        uVar5 = DAT_23003f28;
        uVar6 = extraout_r1;
LAB_23003e6a:
        func_0x23000016(uVar5,uVar6);
      }
    }
    thunk_FUN_0e07e2f8(0x20,0);
  } while( true );
}

