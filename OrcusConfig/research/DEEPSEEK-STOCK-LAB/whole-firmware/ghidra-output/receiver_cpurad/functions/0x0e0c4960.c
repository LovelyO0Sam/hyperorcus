
void FUN_0e0c4960(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  
  uVar3 = DAT_0e0c4a2c;
  uVar2 = DAT_0e0c4a28;
  uVar1 = DAT_0e0c4a24;
  do {
    iVar4 = FUN_0e0c2328(uVar1);
    if (iVar4 == 0) {
      iVar4 = FUN_0e0c2328(uVar2);
      if (iVar4 == 0) {
        iVar4 = FUN_0e0c2328(DAT_0e0c4a40);
        if (iVar4 != 0) {
          FUN_0e0c232e(DAT_0e0c4a44);
          iVar4 = FUN_0e0c2328();
          if (1999 < iVar4) {
            if (*(code **)(DAT_0e0c4a38 + 0x20) != (code *)0x0) {
              (**(code **)(DAT_0e0c4a38 + 0x20))();
            }
            FUN_0e0c233e(DAT_0e0c4a40,0);
            uVar5 = DAT_0e0c4a44;
            goto LAB_0e0c49c4;
          }
        }
      }
      else {
        FUN_0e0c232e(DAT_0e0c4a34);
        iVar4 = FUN_0e0c2328();
        if (1 < iVar4) {
          if (*(code **)(DAT_0e0c4a38 + 0x1c) != (code *)0x0) {
            (**(code **)(DAT_0e0c4a38 + 0x1c))();
          }
          FUN_0e0c233e(uVar2,0);
          uVar5 = DAT_0e0c4a34;
LAB_0e0c49c4:
          FUN_0e0c233e(uVar5);
        }
      }
      iVar4 = FUN_0e0c2328(uVar3);
      if (iVar4 != 0) {
        FUN_0e0c232e(DAT_0e0c4a3c);
        iVar4 = FUN_0e0c2328();
        if (9 < iVar4) {
          if (*(code **)(DAT_0e0c4a38 + 0x28) != (code *)0x0) {
            (**(code **)(DAT_0e0c4a38 + 0x28))();
          }
          FUN_0e0c233e(uVar3,0);
          uVar5 = DAT_0e0c4a3c;
          goto LAB_0e0c498e;
        }
      }
    }
    else {
      FUN_0e0c232e(DAT_0e0c4a30);
      iVar4 = FUN_0e0c2328();
      if (1 < iVar4) {
        FUN_0e0c480c(0);
        FUN_0e0c233e(uVar1,0);
        uVar5 = DAT_0e0c4a30;
LAB_0e0c498e:
        FUN_0e0c233e(uVar5);
      }
    }
    thunk_FUN_0e0bc250(0x20,0);
  } while( true );
}

