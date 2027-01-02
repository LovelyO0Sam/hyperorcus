
void FUN_0e0724c4(undefined4 param_1,undefined4 param_2)

{
  byte bVar1;
  undefined4 uVar2;
  char *pcVar3;
  int iVar4;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  char cVar5;
  undefined1 local_54 [2];
  undefined4 local_52;
  undefined4 local_4e;
  
  pcVar3 = DAT_0e0725a0;
  uVar2 = DAT_0e07259c;
  do {
    FUN_0e07d7f0(DAT_0e0725a4,param_2,0xffffffff,0xffffffff);
    FUN_0e07d594(uVar2,extraout_r1,0xffffffff,0xffffffff);
    *pcVar3 = -0x60;
    switch(pcVar3[4]) {
    case '\0':
      FUN_0e072010();
      break;
    case '\x01':
      FUN_0e070c98();
      break;
    case '\x02':
      FUN_0e071bd0();
      break;
    case '\x03':
      FUN_0e071a50();
      break;
    case '\x04':
      FUN_0e071df8();
      break;
    default:
      cVar5 = -0x5d;
      goto LAB_0e072524;
    }
    if (*pcVar3 == -0x60) {
      cVar5 = -0x5f;
LAB_0e072524:
      *pcVar3 = cVar5;
    }
    if (pcVar3[2] == '\0') {
      *DAT_0e0725ac = 0;
    }
    else {
      if (*DAT_0e0725a8 == '\0') {
        if (((*pcVar3 == -0x5e) && (pcVar3[4] == '\x04')) && (pcVar3[5] == -0x7f)) {
          local_54[0] = 8;
          local_52 = *(undefined4 *)DAT_0e0725a0;
          local_4e = *(undefined4 *)(DAT_0e0725a0 + 4);
        }
        else {
          bVar1 = pcVar3[3];
          FUN_0e088668(&local_52,pcVar3,bVar1 + 6);
          local_54[0] = (undefined1)(bVar1 + 6);
        }
        cVar5 = '2';
        do {
          iVar4 = thunk_FUN_23003fd0(5,local_54);
          if (iVar4 == 1) break;
          cVar5 = cVar5 + -1;
          FUN_0e07e2f8(0x3f,0);
        } while (cVar5 != '\0');
      }
      *DAT_0e0725ac = 0;
    }
    FUN_0e07d684(uVar2);
    param_2 = extraout_r1_00;
  } while( true );
}

