
void FUN_0e06d298(void)

{
  char *pcVar1;
  int *piVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  char extraout_r1;
  int iVar6;
  int extraout_r3;
  undefined8 uVar7;
  
  uVar3 = DAT_0e06d478;
  piVar2 = DAT_0e06d474;
  pcVar1 = DAT_0e06d470;
LAB_0e06d2a0:
  FUN_0e06e6e0();
  if (*pcVar1 != '\0') goto LAB_0e06d2d6;
  FUN_0e06a870();
  iVar6 = *piVar2;
  if (iVar6 != 0) goto LAB_0e06d2f6;
  uVar7 = FUN_0e06d210(*(undefined2 *)(DAT_0e06d47c + 0x42));
  iVar6 = (int)((ulonglong)uVar7 >> 0x20);
  if ((int)uVar7 != 1) goto LAB_0e06d33c;
LAB_0e06d2be:
  do {
    FUN_0e080404(uVar3,1);
    do {
      do {
        while( true ) {
          iVar6 = FUN_0e06d210(8);
          if (iVar6 == 0) {
            FUN_0e080404(uVar3,1);
          }
LAB_0e06d2d6:
          iVar6 = FUN_0e0803fe(uVar3);
          if (((iVar6 == 1) || (iVar6 = FUN_0e0803fe(DAT_0e06d484), iVar6 == 1)) ||
             (iVar6 = FUN_0e0803fe(DAT_0e06d488), iVar6 == 1)) {
            FUN_0e06e6e0();
            iVar6 = FUN_0e0803fe(DAT_0e06d480);
            if (iVar6 == 1) {
              FUN_0e06ed5c();
            }
            else {
              iVar6 = FUN_0e06ffc8();
              if (iVar6 != 1) {
                FUN_0e06e610();
                FUN_0e06e6e0();
                FUN_0e06dd7c();
                FUN_0e06c5e4();
                FUN_0e06e6e0();
                FUN_0e06acd8();
                FUN_0e06d820();
                FUN_0e06e6e0();
                iVar6 = FUN_0e0729b0();
                if (iVar6 != 0) {
                  FUN_0e06e6e0();
                  iVar5 = FUN_0e072a64(iVar6);
                  if (iVar5 == 1) {
                    FUN_0e0728c4(iVar6);
                  }
                  else if (iVar5 == 0) {
                    FUN_0e072a20(iVar6);
                  }
                  FUN_0e06e6e0();
                }
                FUN_0e06e6e0();
                iVar6 = FUN_0e06ffc8();
                if (iVar6 == 0) {
                  FUN_0e070754();
                  FUN_0e06ff90(0);
                }
                else {
                  iVar6 = FUN_0e06ffc8();
                  if (iVar6 == 1) {
                    FUN_0e0745b0();
                    FUN_0e06c560();
                    FUN_0e06ffd4();
                  }
                }
                FUN_0e06e6e0();
                FUN_0e06defc();
                thunk_FUN_0e06d044();
                FUN_0e069a94();
                FUN_0e080404(uVar3,0);
                FUN_0e080404(DAT_0e06d49c);
                if (*DAT_0e06d4a0 != '\0') {
                  *DAT_0e06d4a0 = extraout_r1;
                  uVar4 = DAT_0e06d488;
                  *DAT_0e06d4a4 = extraout_r1;
                  iVar6 = FUN_0e0803fe(uVar4);
                  if (iVar6 == 0) {
                    FUN_0e0734d4();
                  }
                }
                FUN_0e06e6e0();
                FUN_0e06e834();
                FUN_0e06d28c();
                goto LAB_0e06d2a0;
              }
              FUN_0e06ed5c(2);
              *(undefined4 *)(DAT_0e06d490 + 0xff0) = DAT_0e06d498;
              FUN_0e085394(1000);
            }
          }
          else {
            *DAT_0e06d48c = *DAT_0e06d48c + -1;
            iVar6 = FUN_0e0803fe();
            if (iVar6 != 0) {
              FUN_0e07e2c0(0x61b,0);
              goto LAB_0e06d2a0;
            }
            FUN_0e06ed5c(3);
            *(undefined4 *)(DAT_0e06d490 + 0xff4) = DAT_0e06d494;
            disableIRQinterrupts();
          }
          FUN_0e06d17c();
          iVar6 = extraout_r3;
LAB_0e06d2f6:
          if (iVar6 != 0x11) break;
          uVar7 = FUN_0e06d210(*(undefined2 *)(DAT_0e06d47c + 0x42));
          iVar6 = (int)((ulonglong)uVar7 >> 0x20);
          if ((int)uVar7 == 0) goto LAB_0e06d2be;
LAB_0e06d308:
          iVar6 = FUN_0e06d210(*(undefined2 *)(iVar6 + 0x49));
          if (iVar6 == 0) goto LAB_0e06d2be;
        }
        if (iVar6 == 0x10) {
          uVar7 = FUN_0e06d210(*(undefined2 *)(DAT_0e06d47c + 0x42));
          iVar6 = (int)((ulonglong)uVar7 >> 0x20);
          if ((int)uVar7 != 1) goto LAB_0e06d308;
          goto LAB_0e06d2be;
        }
      } while (iVar6 != 1);
      uVar7 = FUN_0e06d210(*(undefined2 *)(DAT_0e06d47c + 0x42));
      iVar6 = (int)((ulonglong)uVar7 >> 0x20);
      if ((int)uVar7 == 0) break;
LAB_0e06d33c:
      iVar6 = FUN_0e06d210(*(undefined2 *)(iVar6 + 0x49));
    } while (iVar6 != 1);
  } while( true );
}

