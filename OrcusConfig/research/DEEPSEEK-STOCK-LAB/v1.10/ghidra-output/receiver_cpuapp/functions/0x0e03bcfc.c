
void FUN_0e03bcfc(char *param_1)

{
  char cVar1;
  undefined1 *puVar2;
  undefined4 uVar3;
  char *pcVar4;
  int iVar5;
  undefined4 uVar6;
  
  pcVar4 = DAT_0e03bf94;
  puVar2 = DAT_0e03bf80;
  uVar3 = DAT_0e03bf5c;
  uVar6 = DAT_0e03bf58;
  if (((*param_1 == 'U') && (param_1[1] == -0x56)) && (param_1[2] == '\0')) {
    cVar1 = param_1[3];
    if (cVar1 == '\0') {
      *DAT_0e03bf48 = 1;
      uVar6 = DAT_0e03bf54;
      puVar2 = DAT_0e03bf50;
      if (*DAT_0e03bf4c != '\x01') {
        *DAT_0e03bf50 = 1;
        while (iVar5 = FUN_0e03f860(uVar6,puVar2,0,0), iVar5 != 0) {
          thunk_FUN_0e040598(0x9d,0);
        }
      }
    }
    else if (cVar1 == '\x01') {
      *DAT_0e03bf48 = 0;
      FUN_0e042fe0(uVar3,0,uVar6);
      uVar6 = DAT_0e03bf54;
      puVar2 = DAT_0e03bf50;
      *DAT_0e03bf50 = 0x17;
      while (iVar5 = FUN_0e03f860(uVar6,puVar2,0,0), iVar5 != 0) {
        thunk_FUN_0e040598(0x9d,0);
      }
    }
    else if (cVar1 == '\x10') {
      *DAT_0e03bf48 = 0;
      FUN_0e042fe0(uVar3,0,uVar6);
      uVar6 = DAT_0e03bf54;
      puVar2 = DAT_0e03bf50;
      *DAT_0e03bf50 = 1;
      while (iVar5 = FUN_0e03f860(uVar6,puVar2,0,0), iVar5 != 0) {
        thunk_FUN_0e040598(0x9d,0);
      }
    }
    else {
      if (cVar1 == '\x02') {
        FUN_0e03b2d8();
        *DAT_0e03bf60 = 1;
        FUN_0e040158(DAT_0e03bf64);
        FUN_0e040158(DAT_0e03bf68);
        FUN_0e041226(1);
        return;
      }
      if (cVar1 == '\x03') {
        *DAT_0e03bf6c = 1;
        *DAT_0e03bf70 = 0;
        FUN_0e03c168();
        FUN_0e03c334();
        FUN_0e03b404();
        FUN_0e03bbcc();
        uVar6 = *DAT_0e03bf74;
        *DAT_0e03bf74 = 1;
        *DAT_0e03bf60 = 0;
        *DAT_0e03bf78 = 0;
        *DAT_0e03bf7c = 1;
        FUN_0e040394(DAT_0e03bf64,0,uVar6);
        FUN_0e040394(DAT_0e03bf68);
        puVar2 = DAT_0e03bf80;
        DAT_0e03bf80[1] = 0;
        uVar6 = DAT_0e03bf84;
        *puVar2 = 0x16;
        while (iVar5 = FUN_0e03f860(uVar6,puVar2,0,0), iVar5 != 0) {
          thunk_FUN_0e040598(0x9d,0);
        }
      }
      else if (cVar1 == '\x04') {
        *DAT_0e03bf88 = 0;
      }
      else if (cVar1 == '\x05') {
        *DAT_0e03bf88 = 1;
      }
      else if (cVar1 == '\x06') {
        *DAT_0e03bf8c = 1;
        *puVar2 = 0x16;
        uVar6 = DAT_0e03bf84;
        puVar2[1] = 0;
        while (iVar5 = FUN_0e03f860(uVar6,puVar2,0,0), iVar5 != 0) {
          thunk_FUN_0e040598(0x9d,0);
        }
      }
      else if (cVar1 == '\a') {
        *DAT_0e03bf8c = 0;
        uVar6 = DAT_0e03bf84;
        *puVar2 = 0x16;
        puVar2[1] = 0;
        while (iVar5 = FUN_0e03f860(uVar6,puVar2,0,0), iVar5 != 0) {
          thunk_FUN_0e040598(0x9d,0);
        }
      }
      else if (cVar1 == '\b') {
        *DAT_0e03bf90 = 1;
        uVar6 = DAT_0e03bf84;
        *DAT_0e03bf94 = '\x01';
        *puVar2 = 0x16;
        puVar2[1] = 0;
        while (iVar5 = FUN_0e03f860(uVar6,puVar2,0,0), iVar5 != 0) {
          thunk_FUN_0e040598(0x9d,0);
        }
      }
      else if (cVar1 == '\t') {
        *DAT_0e03bf90 = 0;
        uVar6 = DAT_0e03bf84;
        puVar2 = DAT_0e03bf80;
        if (*pcVar4 != '\0') {
          *DAT_0e03bf80 = 0x16;
          puVar2[1] = 0;
          while (iVar5 = FUN_0e03f860(uVar6,puVar2,0,0), iVar5 != 0) {
            thunk_FUN_0e040598(0x9d,0);
          }
          *pcVar4 = '\0';
        }
      }
      else if (cVar1 == -1) {
        FUN_0e03b2d8();
        FUN_0e041226(1);
        disableIRQinterrupts();
        DataSynchronizationBarrier(0xf);
        *(uint *)(DAT_0e03bf98 + 0xc) = DAT_0e03bf9c | *(uint *)(DAT_0e03bf98 + 0xc) & 0x700;
        DataSynchronizationBarrier(0xf);
        do {
                    /* WARNING: Do nothing block with infinite loop */
        } while( true );
      }
    }
  }
  return;
}

