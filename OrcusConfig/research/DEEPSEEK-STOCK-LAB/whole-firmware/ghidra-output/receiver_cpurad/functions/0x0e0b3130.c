
void FUN_0e0b3130(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  char *pcVar2;
  undefined4 extraout_r1;
  char *pcVar3;
  undefined4 extraout_r1_00;
  undefined4 extraout_r1_01;
  undefined4 extraout_r1_02;
  uint uVar4;
  char cVar5;
  uint uVar6;
  undefined8 uVar7;
  undefined1 local_54;
  undefined1 auStack_53 [67];
  
  pcVar2 = DAT_0e0b31e0;
  uVar1 = DAT_0e0b31dc;
  do {
    while (FUN_0e0bb748(uVar1,param_2,0xffffffff,0xffffffff), pcVar2[2] != '\x02') {
      *pcVar2 = -0x60;
      if (pcVar2[4] == '\0') {
        FUN_0e0b2ec4();
        param_2 = extraout_r1_01;
LAB_0e0b31cc:
        if (*pcVar2 != -0x60) goto LAB_0e0b3182;
        cVar5 = -0x5f;
      }
      else {
        if (pcVar2[4] == '\x06') {
          FUN_0e0b2d98();
          param_2 = extraout_r1_02;
          goto LAB_0e0b31cc;
        }
        cVar5 = -0x5d;
        param_2 = extraout_r1;
      }
      *pcVar2 = cVar5;
LAB_0e0b3182:
      *DAT_0e0b31e8 = 0;
    }
    uVar7 = thunk_EXT_FUN_23000738();
    param_2 = (undefined4)((ulonglong)uVar7 >> 0x20);
    uVar6 = 0;
    if ((int)uVar7 == 8) {
      pcVar3 = DAT_0e0b31e4;
      uVar4 = 0;
      while ((byte)pcVar2[3] != uVar6) {
        pcVar3 = pcVar3 + 1;
        uVar6 = uVar6 + 1 & 0xff;
        if (*pcVar3 != '\0') {
          uVar4 = uVar6;
        }
      }
      FUN_0e0c27fa(auStack_53,pcVar2,uVar4 + 6);
      local_54 = (undefined1)(uVar4 + 6);
      cVar5 = '2';
      do {
        uVar7 = thunk_FUN_23002936(5,&local_54);
        param_2 = (undefined4)((ulonglong)uVar7 >> 0x20);
        if ((int)uVar7 == 1) break;
        cVar5 = cVar5 + -1;
        FUN_0e0bc250(0x3f,0);
        param_2 = extraout_r1_00;
      } while (cVar5 != '\0');
      goto LAB_0e0b3182;
    }
    *pcVar2 = -0x5c;
    *DAT_0e0b31e8 = 0;
  } while( true );
}

