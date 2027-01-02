
void FUN_0e07249c(undefined4 param_1,undefined4 param_2)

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
  
  pcVar3 = DAT_0e072578;
  uVar2 = DAT_0e072574;
  do {
    FUN_0e07d7b8(DAT_0e07257c,param_2,0xffffffff,0xffffffff);
    FUN_0e07d55c(uVar2,extraout_r1,0xffffffff,0xffffffff);
    *pcVar3 = -0x60;
    switch(pcVar3[4]) {
    case '\0':
      FUN_0e071fe8();
      break;
    case '\x01':
      FUN_0e070c70();
      break;
    case '\x02':
      FUN_0e071ba8();
      break;
    case '\x03':
      FUN_0e071a28();
      break;
    case '\x04':
      FUN_0e071dd0();
      break;
    default:
      cVar5 = -0x5d;
      goto LAB_0e0724fc;
    }
    if (*pcVar3 == -0x60) {
      cVar5 = -0x5f;
LAB_0e0724fc:
      *pcVar3 = cVar5;
    }
    if (pcVar3[2] == '\0') {
      *DAT_0e072584 = 0;
    }
    else {
      if (*DAT_0e072580 == '\0') {
        if (((*pcVar3 == -0x5e) && (pcVar3[4] == '\x04')) && (pcVar3[5] == -0x7f)) {
          local_54[0] = 8;
          local_52 = *(undefined4 *)DAT_0e072578;
          local_4e = *(undefined4 *)(DAT_0e072578 + 4);
        }
        else {
          bVar1 = pcVar3[3];
          FUN_0e0885fc(&local_52,pcVar3,bVar1 + 6);
          local_54[0] = (undefined1)(bVar1 + 6);
        }
        cVar5 = '2';
        do {
          iVar4 = thunk_FUN_23003fd0(5,local_54);
          if (iVar4 == 1) break;
          cVar5 = cVar5 + -1;
          FUN_0e07e2c0(0x3f,0);
        } while (cVar5 != '\0');
      }
      *DAT_0e072584 = 0;
    }
    FUN_0e07d64c(uVar2);
    param_2 = extraout_r1_00;
  } while( true );
}

